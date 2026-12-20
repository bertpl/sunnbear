"""`BenchmarkSuiteDetailedResults` holds every solve of the core solver configs on the test problems of a suite.

`SOLVE_RESULTS_SCHEMA` defines the columns of its table of solves.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Self

import polars as pl
from counted_float import FlopType

from sunnbear._core.benchmark.aggregation import DERIVED_RESULTS_SCHEMA, add_derived_results
from sunnbear._core.benchmark.runner import RESULTS_SCHEMA, solver_flop_count_column_name
from sunnbear._core.problems.core import ProblemId
from sunnbear._core.utils.parquet import parquet_file_content

from .benchmark_suite import BenchmarkSuite

# The table of solves stores only the columns that do not follow from others, under the names of `RESULTS_SCHEMA` and
# `DERIVED_RESULTS_SCHEMA`:
# - `u`, `v`, `xtol` and `c` follow from the sample's index, the shipped Monte Carlo tuples and the test problem's
#   c-range; `mc_size`, `max_fevals` and `solver_version` are the same on every row, or on every row of 1 config;
# - `wall_time_ns` is not reproducible, and `is_correct` holds what a statistic needs of `x_found` and `status`;
# - `solver_flop_cost` is stored beside the raw flop counts, so that a reader needs no flop weights to read the cost.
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

    # --------------------------------------------------------------------------
    #  Files
    # --------------------------------------------------------------------------
    def to_files(self) -> dict[str, bytes]:
        """Return the detailed results as files, each file name mapped to its content.

        The only file is the Parquet table ``solve_results.parquet``, which holds `solve_results`.
        """
        return {_SOLVE_RESULTS_FILE_NAME: parquet_file_content(self.solve_results)}

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_results(cls, results: pl.DataFrame) -> Self:
        """Return the detailed results of the solves of `results`, a table with the columns of `RESULTS_SCHEMA`.

        ``solver_flop_cost`` weighs the flop counts with counted-float's active flop weights, as `add_derived_results`
        does; the benchmark suite pipeline sets no flop weights, so in its worker processes these are counted-float's
        default consensus flop weights.
        """
        return cls(add_derived_results(results).select(list(SOLVE_RESULTS_SCHEMA)))

    @classmethod
    def from_parts(cls, parts: Iterable["BenchmarkSuiteDetailedResults"]) -> Self:
        """Return the detailed results that hold the solves of each of `parts`, in their order."""
        return cls(pl.concat([part.solve_results for part in parts]))

    @classmethod
    def from_files(cls, files: Mapping[str, bytes]) -> Self:
        """Rebuild the detailed results from the output of `to_files`.

        Raises:
            KeyError: If `files` lacks the table of solves.
            ValueError: If the table of solves lacks a column of `SOLVE_RESULTS_SCHEMA`, or has another one.
        """
        return cls(pl.read_parquet(files[_SOLVE_RESULTS_FILE_NAME]))
