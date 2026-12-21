"""`BenchmarkSuiteDetailedResults` holds every solve of the core solver configs on the test problems of a suite.

`SOLVE_RESULTS_SCHEMA` defines the columns of its table of solves.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Self

import numpy as np
import polars as pl
from counted_float import FlopType

from sunnbear._core.benchmark.aggregation import DERIVED_RESULTS_SCHEMA, add_derived_results
from sunnbear._core.benchmark.protocol import MCSolveSettings
from sunnbear._core.benchmark.runner import RESULTS_SCHEMA, solver_flop_count_column_name
from sunnbear._core.problems.core import ProblemId
from sunnbear._core.solvers.core import SolverConfigRegistry
from sunnbear._core.utils.parquet import parquet_file_content

from .benchmark_suite import BenchmarkSuite

# The table of solves keeps the columns of `RESULTS_SCHEMA` under their names, except these:
# - `u`, `v`, `xtol` and `c` follow from the sample's index, the shipped Monte Carlo tuples and the test problem's
#   c-range;
# - `mc_size` and `max_fevals` are the same on every row, and `solver_version` is the same on every row of 1 config;
# - `wall_time_ns` is not reproducible;
# - `x_found` and `status` are dropped because the statistics use them only through `is_correct`.
# The table adds `solver_flop_cost` of `DERIVED_RESULTS_SCHEMA` beside the raw flop counts, so that a reader needs no
# flop weights to read the cost.
SOLVE_RESULTS_SCHEMA: dict[str, pl.DataType] = {
    **{name: RESULTS_SCHEMA[name] for name in ("problem_id", "solver_id", "mc_sample_idx", "n_fevals", "is_correct")},
    **{
        solver_flop_count_column_name(flop_type): RESULTS_SCHEMA[solver_flop_count_column_name(flop_type)]
        for flop_type in FlopType
    },
    "solver_flop_cost": DERIVED_RESULTS_SCHEMA["solver_flop_cost"],
}

_SOLVE_RESULTS_FILE_NAME = "solve_results.parquet"


# ==================================================================================================
#  BenchmarkSuiteDetailedResults
# ==================================================================================================
@dataclass(frozen=True)
class BenchmarkSuiteDetailedResults:
    """`BenchmarkSuiteDetailedResults` holds every solve of the core solver configs on the test problems of a suite.

    The suites of a series are nested, so the detailed results of a series' largest suite hold those of every suite of
    the series, and `filtered_to` returns those of a smaller one.

    Attributes:
        solve_results: 1 row per solve, with the columns of `SOLVE_RESULTS_SCHEMA`, in that order.
    """

    solve_results: pl.DataFrame

    def __post_init__(self) -> None:
        """Check that `solve_results` has the columns of `SOLVE_RESULTS_SCHEMA`, in that order.

        Raises:
            ValueError: If a column is missing, has another type, is out of order, or is not in the schema.
        """
        if list(self.solve_results.schema.items()) != list(SOLVE_RESULTS_SCHEMA.items()):
            raise ValueError(
                "The detailed results need the columns of SOLVE_RESULTS_SCHEMA, in order; got "
                f"{self.solve_results.schema}."
            )

    @property
    def problem_ids(self) -> frozenset[ProblemId]:
        """Return the ids of the test problems that the solves cover."""
        return frozenset(map(ProblemId.from_string, self.solve_results["problem_id"].unique()))

    def filtered_to(self, suite: BenchmarkSuite) -> Self:
        """Return the detailed results of the solves on the test problems of `suite`, in the order of the rows.

        Raises:
            ValueError: If a test problem of `suite` has no solves in these detailed results.
        """
        missing_problem_ids = set(suite.problem_ids) - self.problem_ids
        if missing_problem_ids:
            raise ValueError(
                f"The detailed results hold no solves of {len(missing_problem_ids)} test problems of {suite.name}, "
                f"e.g. {min(map(str, missing_problem_ids))}."
            )
        else:
            return type(self)(self.solve_results.filter(pl.col("problem_id").is_in(list(map(str, suite.problem_ids)))))

    def to_results(self) -> pl.DataFrame:
        """Return the solves as a results table: the `RESULTS_SCHEMA` columns it can rebuild, and ``solver_flop_cost``.

        The table adds the columns missing from the detailed results, as `run_benchmark` writes them:

        - ``solver_version``, of the installed solver config;
        - ``mc_size``, the number of solves per test problem and config;
        - ``u``, ``v``, ``xtol``, ``c`` and ``max_fevals``, which `MCSolveSettings` computes from the shipped tuples and
          from each test problem's c-range in the shipped build details; `MCSolveSettings` computes these values with
          `DEFAULT_N_BISECTION_FEVALS`, as the pipeline's solves did.

        ``x_found``, ``status`` and ``wall_time_ns`` are not stored, so the table lacks them. The rows keep their order.
        The added columns describe the solves only for detailed results of a run over the shipped tuples, with the
        c-ranges of the shipped build details and `DEFAULT_N_BISECTION_FEVALS`, such as the shipped detailed results.

        Raises:
            ValueError: If a test problem has no c-range in the shipped build details.
            ArtifactError: If the shipped build details cannot be loaded.
        """
        # The import sits here, because a module-level import would be circular: `built_in_loaders` imports this
        # package.
        from sunnbear._core.benchmark.suites.built_in_loaders import load_test_problems

        mc_size = self.solve_results["mc_sample_idx"].n_unique()
        sample_tables = []
        for problem in load_test_problems(sorted(self.problem_ids, key=str)):
            settings = MCSolveSettings.from_test_problem_over_shipped_tuples(problem)
            sample_tables.append(
                pl.DataFrame(
                    {
                        "problem_id": [str(problem.id)] * mc_size,
                        "mc_sample_idx": np.arange(mc_size),
                        "u": settings.mc_tuples.u[:mc_size],
                        "v": settings.mc_tuples.v[:mc_size],
                        "xtol": settings.xtols[:mc_size],
                        "c": settings.cs[:mc_size],
                        "max_fevals": [settings.max_fevals] * mc_size,
                    },
                    schema_overrides={name: RESULTS_SCHEMA[name] for name in ("mc_sample_idx", "max_fevals")},
                )
            )
        solver_ids = sorted(self.solve_results["solver_id"].unique())
        solver_versions = pl.DataFrame(
            {
                "solver_id": solver_ids,
                "solver_version": [
                    SolverConfigRegistry.config_from_id(solver_id).solver_cls.version for solver_id in solver_ids
                ],
            },
            schema_overrides={"solver_version": RESULTS_SCHEMA["solver_version"]},
        )
        results_table = (
            self.solve_results.with_row_index("_row")
            .join(pl.concat(sample_tables), on=["problem_id", "mc_sample_idx"], how="left")
            .join(solver_versions, on="solver_id", how="left")
            .with_columns(pl.lit(mc_size, dtype=RESULTS_SCHEMA["mc_size"]).alias("mc_size"))
            .sort("_row")
        )
        return results_table.select(
            [name for name in RESULTS_SCHEMA if name in results_table.columns] + ["solver_flop_cost"]
        )

    # --------------------------------------------------------------------------
    #  Files
    # --------------------------------------------------------------------------
    def to_files(self) -> dict[str, bytes]:
        """Return the detailed results as files, each file name mapped to its content."""
        return {_SOLVE_RESULTS_FILE_NAME: parquet_file_content(self.solve_results)}

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_results(cls, results: pl.DataFrame) -> Self:
        """Return the detailed results of the solves of `results`, a table with the columns of `RESULTS_SCHEMA`.

        ``solver_flop_cost`` weighs the flop counts with counted-float's active flop weights, as `add_derived_results`
        does.
        """
        return cls(add_derived_results(results).select(list(SOLVE_RESULTS_SCHEMA)))

    @classmethod
    def from_files(cls, files: Mapping[str, bytes]) -> Self:
        """Rebuild the detailed results from the output of `to_files`.

        Raises:
            KeyError: If `files` lacks the table of solves.
            ValueError: If the table of solves does not have the columns of `SOLVE_RESULTS_SCHEMA`, with their types, in
                that order.
        """
        return cls(pl.read_parquet(files[_SOLVE_RESULTS_FILE_NAME]))
