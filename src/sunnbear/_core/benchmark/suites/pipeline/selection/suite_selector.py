"""`SuiteSelector` is the base class of the selectors, which each select the benchmark suites of 1 series by max-div.

A selector selects the largest suite of its series among the candidates that `build_series_candidate_pool` keeps for
the series, and each smaller suite among the members of the next larger one.
`SuiteSelector.select_diverse_problem_ids` runs each of these searches, and `SuiteSelector.compute_diversity_score`
scores a given set of candidates by the objective of the selector's series.

A search runs `SELECTION_N_WORKERS` max-div workers in max-div's dynamic groups: the workers of a group share their
best selection at fixed iteration counts, and the groups merge as the search goes on, until 1 group holds every
worker.

A search is reproducible, because:

- it runs `SELECTION_N_WORKERS` workers, whatever the machine;
- each worker has a budget of iterations, not of time, so the workers share their best selections at the same
  iteration counts in every run;
- the workers' seeds derive from the selector's seed.

Each search logs max-div's tabular progress rows to stdout. max-div prints a row at growing intervals of time, so the
number of rows grows only with the logarithm of the search's duration.
"""

import warnings
from abc import ABC, abstractmethod
from collections.abc import Callable, Collection, Sequence
from typing import ClassVar

import numpy as np
from max_div import (
    Constraint,
    MaxDivProblem,
    MaxDivSolverBuilder,
    ParallelMaxDivSolverBuilder,
    Verbosity,
    iterations,
)
from max_div.solver import ParallelSolvingWarning

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteSeries
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStopError
from sunnbear._core.problems.core import ProblemId

from .candidate_pool import CandidatePool
from .suite_edi_bin_info import SuiteEdiBinInfo
from .suite_selection_details import SuiteSelectionDetails
from .suite_separation_info import SuiteSeparationInfo

# max-div's search runs this many workers, whatever the machine, so that the selection does not depend on the number of
# CPUs. More workers than cores run more iterations per second in total on the largest searches, although each worker
# runs slower.
SELECTION_N_WORKERS = 32


# ==================================================================================================
#  SuiteSelector
# ==================================================================================================
class SuiteSelector(ABC):
    """A `SuiteSelector` selects the benchmark suites of 1 series, each smaller suite inside the next larger one.

    A subclass sets `series`, and implements:

    - `_build_max_div_problem`, which holds the objective of the series' searches;
    - `_select_suite_details`, which selects 1 suite under the constraints of the series.

    A subclass may also override:

    - `build_series_candidate_pool`, to narrow the series' candidates;
    - `_select_largest_suite_details`, to change how its largest suite is selected; a search among other candidates
      than those that `build_series_candidate_pool` keeps also needs an override of `list_search_candidate_counts`.

    A selector only selects: its `BenchmarkSuiteSeries` creates each suite from the selected candidates.

    Attributes:
        series: The series whose suites the selector selects.
    """

    series: ClassVar[BenchmarkSuiteSeries]

    def __init__(
        self, *, seed: int, iterations_per_candidate: int, on_search_finish: Callable[[int], None] | None = None
    ) -> None:
        """Create the selector, whose max-div searches all use `seed`.

        Args:
            seed: The seed of each max-div search; 2 selectors with the same arguments select the same suites.
            iterations_per_candidate: The iterations of each max-div worker per candidate of a search. Each search
                starts `SELECTION_N_WORKERS` worker processes, whatever the machine.
            on_search_finish: Called after each search with the search's number of candidates; ``None`` for no call.
        """
        self.seed = seed
        self.iterations_per_candidate = iterations_per_candidate
        self.on_search_finish = on_search_finish

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    def select_suite_details(
        self, candidate_pool: CandidatePool, *, largest_suite_size: int
    ) -> list[SuiteSelectionDetails]:
        """Return the selection details of the series' suites up to `largest_suite_size`, from the largest down.

        The largest suite is selected among the candidates of `candidate_pool` that `build_series_candidate_pool`
        keeps. The suite of each smaller size that the series declares is selected among the members of the next larger
        suite.

        Raises:
            ValueError: If `build_series_candidate_pool` keeps fewer candidates than the largest suite needs.
            PipelineStopError: If a selection misses a required candidate, as `select_diverse_problem_ids` describes.
        """
        series_candidate_pool = self.build_series_candidate_pool(candidate_pool)
        selection_details = self._select_largest_suite_details(series_candidate_pool, size=largest_suite_size)
        all_selection_details = [selection_details]
        for size in self._list_smaller_suite_sizes(largest_suite_size=largest_suite_size):
            selection_details = self._select_suite_details(
                series_candidate_pool.subset(selection_details.benchmark_suite.problem_ids), size=size
            )
            all_selection_details.append(selection_details)
        return all_selection_details

    def select_diverse_problem_ids(
        self,
        candidate_pool: CandidatePool,
        *,
        selection_size: int,
        constraints: Sequence[Constraint] = (),
        required_problem_ids: Collection[ProblemId] = (),
    ) -> tuple[ProblemId, ...]:
        """Return the most diverse selection of `candidate_pool` that holds `required_problem_ids`.

        max-div searches, by the objective of `_build_max_div_problem`, for a selection of the required candidates plus
        `selection_size` other candidates, under `constraints` and, when there are required candidates, 1 more
        constraint: the selection holds all of them.

        max-div meets every constraint that can be met. When the constraints cannot all be met, max-div returns the
        selection that comes closest to them.

        The search prints max-div's tabular progress rows to stdout, and `on_search_finish` is called once it ends.

        Args:
            candidate_pool: The candidates to select from.
            selection_size: The number of selected candidates beyond the required ones.
            constraints: max-div constraints on the rows of `candidate_pool`'s feature matrix.
            required_problem_ids: The candidates of `candidate_pool` that must be in the selection.

        Returns:
            The ids of the selected candidates, the required ones included, in the order of `candidate_pool`.

        Raises:
            ValueError: If `candidate_pool` holds fewer than `selection_size` candidates that are not required.
            PipelineStopError: If the selection misses a required candidate.
        """
        problem_ids = candidate_pool.feature_matrix.problem_ids
        required_problem_id_set = set(required_problem_ids)
        n_non_required_candidates = len(set(problem_ids) - required_problem_id_set)
        if n_non_required_candidates < selection_size:
            raise ValueError(
                f"A pool of {n_non_required_candidates} candidates that are not required cannot fill a selection of "
                f"{selection_size}."
            )
        else:
            # --- constraints --------------------
            all_constraints = list(constraints)
            if required_problem_id_set:
                row_index_by_problem_id = candidate_pool.feature_matrix.row_index_by_problem_id
                all_constraints.append(
                    Constraint(
                        int_set={row_index_by_problem_id[problem_id] for problem_id in required_problem_id_set},
                        min_count=len(required_problem_id_set),
                        max_count=len(required_problem_id_set),
                    )
                )

            # --- search -------------------------
            max_div_problem = self._build_max_div_problem(
                candidate_pool, k=len(required_problem_id_set) + selection_size, constraints=all_constraints
            )
            with warnings.catch_warnings():
                # max-div warns when the workers outnumber the cores, and `SELECTION_N_WORKERS` sets more workers than
                # most machines have cores, on purpose.
                warnings.simplefilter("ignore", ParallelSolvingWarning)
                solver = (
                    ParallelMaxDivSolverBuilder(max_div_problem)
                    .with_seed(self.seed)
                    .with_workers(
                        iterations(
                            self.compute_search_iterations_per_worker(
                                len(problem_ids), iterations_per_candidate=self.iterations_per_candidate
                            )
                        ),
                        n_workers=SELECTION_N_WORKERS,
                    )
                    .build()
                )
                i_selected = solver.solve(verbosity=Verbosity.TABULAR).i_selected
            if self.on_search_finish is not None:
                self.on_search_finish(len(problem_ids))

            # --- check --------------------------
            selected_problem_ids = tuple(problem_ids[idx] for idx in sorted(i_selected))
            n_missing_required_candidates = len(required_problem_id_set - set(selected_problem_ids))
            if n_missing_required_candidates:
                raise PipelineStopError(
                    f"The selection misses {n_missing_required_candidates} of the {len(required_problem_id_set)} "
                    "required candidates."
                )
            else:
                return selected_problem_ids

    @classmethod
    def compute_diversity_score(cls, candidate_pool: CandidatePool) -> float:
        """Return the diversity score of all candidates of `candidate_pool`, by the objective of the series.

        max-div scores the selection that holds all candidates without searching, so the score equals the score that
        the search of `select_diverse_problem_ids` assigns to a selection of exactly these candidates.
        """
        n_candidates = len(candidate_pool.feature_matrix.problem_ids)
        max_div_problem = cls._build_max_div_problem(candidate_pool, k=n_candidates, constraints=())
        solution = (
            MaxDivSolverBuilder(max_div_problem)
            .with_initial_selection(np.arange(n_candidates))
            .build()
            .solve(verbosity=Verbosity.SILENT)
        )
        return float(solution.score.diversity)

    @classmethod
    def build_series_candidate_pool(cls, candidate_pool: CandidatePool) -> CandidatePool:
        """Return the pool of the candidates of `candidate_pool` that a suite of the series may hold: all of them."""
        return candidate_pool

    @classmethod
    def count_series_candidates(cls, candidate_pool: CandidatePool) -> int:
        """Return the number of candidates of `candidate_pool` that `build_series_candidate_pool` keeps."""
        return len(cls.build_series_candidate_pool(candidate_pool).feature_matrix.problem_ids)

    @classmethod
    def list_search_candidate_counts(cls, candidate_pool: CandidatePool, *, largest_suite_size: int) -> list[int]:
        """Return the number of candidates of each search of `select_suite_details`, in the order of the searches.

        The largest suite, of `largest_suite_size`, is searched among the candidates of `candidate_pool` that
        `build_series_candidate_pool` keeps, and each smaller suite among the members of the next larger suite.

        A subclass that overrides `_select_largest_suite_details` with a search among other candidates overrides this
        method too, so that the list still matches the searches of `select_suite_details`.
        """
        n_series_candidates = cls.count_series_candidates(candidate_pool)
        suite_sizes = [largest_suite_size, *cls._list_smaller_suite_sizes(largest_suite_size=largest_suite_size)]
        return [n_series_candidates, *suite_sizes[:-1]]

    @staticmethod
    def compute_search_iterations_per_worker(n_candidates: int, *, iterations_per_candidate: int) -> int:
        """Return the number of iterations per max-div worker of a search among `n_candidates` candidates.

        The budget is `iterations_per_candidate` per candidate, and at least 1 iteration.
        """
        return max(1, iterations_per_candidate * n_candidates)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _select_largest_suite_details(
        self, series_candidate_pool: CandidatePool, *, size: int
    ) -> SuiteSelectionDetails:
        """Return the selection details of the series' largest suite, of `size`, from `series_candidate_pool`."""
        return self._select_suite_details(series_candidate_pool, size=size)

    @abstractmethod
    def _select_suite_details(self, candidate_pool: CandidatePool, *, size: int) -> SuiteSelectionDetails:
        """Return the selection details of the series' suite of `size`, selected from `candidate_pool`.

        The suite's diversity score is the score of its own test problems.
        """

    def _build_suite_selection_details(
        self, suite_test_problems: CandidatePool, *, edi_bin_info: SuiteEdiBinInfo | None = None
    ) -> SuiteSelectionDetails:
        """Return the selection details of the suite that holds the candidates of `suite_test_problems`.

        The suite's diversity score and separations are computed from its own test problems.
        """
        return SuiteSelectionDetails(
            benchmark_suite=self.series.create_suite(suite_test_problems.feature_matrix.problem_ids),
            diversity=self.compute_diversity_score(suite_test_problems),
            edi_bin_info=edi_bin_info,
            separation_info=SuiteSeparationInfo.from_candidate_pool(suite_test_problems),
        )

    @classmethod
    def _list_smaller_suite_sizes(cls, *, largest_suite_size: int) -> list[int]:
        """Return the sizes of the series below `largest_suite_size`, from the largest down."""
        return sorted((size for size in cls.series.sizes if size < largest_suite_size), reverse=True)

    @staticmethod
    @abstractmethod
    def _build_max_div_problem(
        candidate_pool: CandidatePool, *, k: int, constraints: Sequence[Constraint]
    ) -> MaxDivProblem:
        """Return the max-div problem of selecting `k` candidates of `candidate_pool` under `constraints`.

        The problem holds the objective of the series' searches, and the vector that max-div receives for each
        candidate.
        """
