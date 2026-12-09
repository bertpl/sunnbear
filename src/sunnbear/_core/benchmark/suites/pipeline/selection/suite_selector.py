"""`SuiteSelector` is the base class of the selectors, which each select the benchmark suites of 1 series by max-div.

A selector selects the largest suite of its series among the candidates that `build_series_candidate_pool` keeps for
the series, and each smaller suite among the members of the next larger one. `SuiteSelector.select_diverse_problem_ids` runs each of these searches, and
`SuiteSelector.compute_diversity_score` scores a given set of candidates by the same objective.

The objective, which `SuiteSelector._build_max_div_problem` defines, is the geometric mean, with equal weights, of the
geometric mean separation under each of 2 distances, where a selected candidate's separation is its distance to the
nearest other selected candidate:

- the L1 distance between the scaled feature vectors, in which every feature block has a mean pairwise L1 distance
  of 1;
- the distance between the log2 of the EDIs, so that 2 EDIs compare by their ratio; this distance makes the search
  spread the selected EDIs within each tier.

The geometric mean weighs every selected candidate's separation equally. A statistic that weighs the smallest
separations more would let the difficulty tiers whose candidates lie closest together decide the selection.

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
from abc import ABC
from collections.abc import Callable, Collection, Sequence
from typing import ClassVar

import numba
import numpy as np
from max_div import (
    Constraint,
    MaxDivProblem,
    MaxDivSolverBuilder,
    ParallelMaxDivSolverBuilder,
    Verbosity,
    iterations,
)
from max_div.metrics import DistanceMetric, DiversityMetric, HybridDiversityMetric
from max_div.solver import ParallelSolvingWarning

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteSeries
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStopError
from sunnbear._core.problems.core import ProblemId

from .candidate_pool import CandidatePool
from .quota_fulfillment import QuotaFulfillment
from .share_quota import ShareQuota
from .suite_selection_details import SuiteSelectionDetails

# max-div's search runs this many workers, whatever the machine, so that the selection does not depend on the number of
# CPUs. More workers than cores run more iterations per second in total on the largest searches, although each worker
# runs slower.
SELECTION_N_WORKERS = 32


# ==================================================================================================
#  SuiteSelector
# ==================================================================================================
class SuiteSelector(ABC):
    """A `SuiteSelector` selects the benchmark suites of 1 series, each smaller suite inside the next larger one.

    A subclass sets `series`, and may:

    - override `build_series_candidate_pool`, to narrow the series' candidates;
    - set `quotas`;
    - override `_select_largest_suite_details`, to change how its largest suite is selected; a search among other
      candidates than those that `build_series_candidate_pool` keeps also needs an override of
      `list_search_candidate_counts`.

    The suites of every series are selected by the same objective, which `_build_max_div_problem` defines, in the same
    feature space.
    A selector only selects: its `BenchmarkSuiteSeries` creates each suite from the selected candidates.

    Attributes:
        series: The series whose suites the selector selects.
        quotas: The quotas of every suite of the series; empty for a series without quotas.
    """

    series: ClassVar[BenchmarkSuiteSeries]
    quotas: ClassVar[tuple[ShareQuota, ...]] = ()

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
            ValueError: If `build_series_candidate_pool` keeps fewer candidates than the largest suite needs, or a
                share of a quota is not a whole number of candidates, as `select_diverse_problem_ids` describes.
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
        required_problem_ids: Collection[ProblemId] = (),
    ) -> tuple[tuple[ProblemId, ...], tuple[QuotaFulfillment, ...]]:
        """Return the most diverse selection with `required_problem_ids` that best meets `quotas`, and its fulfillments.

        max-div searches, by the objective of this module, for a selection of the required candidates plus
        `selection_size` other candidates, under these constraints:

        - One per quota: the selection holds at least the quota's smallest count and at most its largest count of the
          candidates of the quota's group, with the counts that `ShareQuota.to_count_quota` gives for `selection_size`;
          a group holds only candidates that are not required;
        - One more when there are required candidates: the selection holds all of them.

        max-div meets every constraint that can be met. When the quotas cannot all be met, for example because a group
        holds fewer candidates than its quota's smallest count, max-div returns the selection that comes closest to
        them, and the returned `QuotaFulfillment`s show each quota that the selection misses.

        The search prints max-div's tabular progress rows to stdout, and `on_search_finish` is called once it ends.

        Args:
            candidate_pool: The candidates to select from.
            selection_size: The number of selected candidates beyond the required ones; each quota's shares of
                `selection_size` must be whole numbers of candidates.
            required_problem_ids: The candidates of `candidate_pool` that must be in the selection.

        Returns:
            The ids of the selected candidates, the required ones included, in the order of `candidate_pool`, and the
            `QuotaFulfillment` of each quota, in the order of the class attribute `quotas`.

        Raises:
            ValueError: If `candidate_pool` holds fewer than `selection_size` candidates that are not required, or a
                share of a quota is not a whole number of candidates, as `ShareQuota.to_count_quota` describes.
            PipelineStopError: If the selection misses a required candidate.
        """
        problem_ids = candidate_pool.feature_matrix.problem_ids
        required_problem_id_set = set(required_problem_ids)
        non_required_pool = candidate_pool.subset(
            [problem_id for problem_id in problem_ids if problem_id not in required_problem_id_set]
        )
        n_non_required_candidates = len(non_required_pool.feature_matrix.problem_ids)
        if n_non_required_candidates < selection_size:
            raise ValueError(
                f"A pool of {n_non_required_candidates} candidates that are not required cannot fill a selection of "
                f"{selection_size}."
            )
        else:
            count_quotas = [
                quota.to_count_quota(non_required_pool, selection_size=selection_size) for quota in self.quotas
            ]

            # --- constraints --------------------
            row_index_by_problem_id = candidate_pool.feature_matrix.row_index_by_problem_id
            constraints = [
                constraint
                for count_quota in count_quotas
                if (constraint := count_quota.to_constraint(row_index_by_problem_id)) is not None
            ]
            if required_problem_id_set:
                constraints.append(
                    Constraint(
                        int_set={row_index_by_problem_id[problem_id] for problem_id in required_problem_id_set},
                        min_count=len(required_problem_id_set),
                        max_count=len(required_problem_id_set),
                    )
                )

            # --- search -------------------------
            max_div_problem = self._build_max_div_problem(
                candidate_pool, k=len(required_problem_id_set) + selection_size, constraints=constraints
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

            # --- check and fulfillments ---------
            selected_problem_ids = tuple(problem_ids[idx] for idx in sorted(i_selected))
            n_missing_required_candidates = len(required_problem_id_set - set(selected_problem_ids))
            if n_missing_required_candidates:
                raise PipelineStopError(
                    f"The selection misses {n_missing_required_candidates} of the {len(required_problem_id_set)} "
                    "required candidates."
                )
            else:
                return selected_problem_ids, tuple(
                    count_quota.fulfillment(selected_problem_ids) for count_quota in count_quotas
                )

    @classmethod
    def compute_diversity_score(cls, candidate_pool: CandidatePool) -> float:
        """Return the diversity score of all candidates of `candidate_pool`, by the objective of this module.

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

    def _select_suite_details(
        self, candidate_pool: CandidatePool, *, size: int, required_problem_ids: Collection[ProblemId] = ()
    ) -> SuiteSelectionDetails:
        """Return the selection details of the series' suite of `size`, selected from `candidate_pool`.

        The selection also holds every candidate of `required_problem_ids`; the suite holds only the selected
        candidates that are not required. The suite's diversity score is the score of its own test problems.
        """
        required_problem_id_set = set(required_problem_ids)
        selected_problem_ids, quota_fulfillments = self.select_diverse_problem_ids(
            candidate_pool, selection_size=size, required_problem_ids=required_problem_id_set
        )
        suite_problem_ids = [
            problem_id for problem_id in selected_problem_ids if problem_id not in required_problem_id_set
        ]
        return SuiteSelectionDetails(
            benchmark_suite=self.series.create_suite(suite_problem_ids),
            quota_fulfillments=quota_fulfillments,
            diversity=self.compute_diversity_score(candidate_pool.subset(suite_problem_ids)),
        )

    @classmethod
    def _list_smaller_suite_sizes(cls, *, largest_suite_size: int) -> list[int]:
        """Return the sizes of the series below `largest_suite_size`, from the largest down."""
        return sorted((size for size in cls.series.sizes if size < largest_suite_size), reverse=True)

    @staticmethod
    def _build_max_div_problem(
        candidate_pool: CandidatePool, *, k: int, constraints: Sequence[Constraint]
    ) -> MaxDivProblem:
        """Return the max-div problem of selecting `k` candidates of `candidate_pool` under `constraints`.

        The problem holds the objective of this module. max-div receives each candidate's feature vector with 1 more
        column, the log2 of its EDI; the distance over the features, `l1_distance_over_leading_columns`, leaves that
        column out.
        """
        n_features = candidate_pool.feature_matrix.values.shape[1]
        feature_distance = DistanceMetric.custom(
            l1_distance_over_leading_columns, label="l1_over_features", params=(n_features,)
        )
        return MaxDivProblem.new(
            # max-div takes float32 vectors; the lost precision does not affect the output, which holds the selected
            # candidates, not their vectors.
            np.hstack([candidate_pool.feature_matrix.values, np.log2(candidate_pool.edis)[:, np.newaxis]]),
            k=k,
            distance_metric=feature_distance,
            diversity_metric=HybridDiversityMetric.geomean_of(
                DiversityMetric.geomean_separation().over(feature_distance),
                DiversityMetric.geomean_separation().over(DistanceMetric.along_axis(n_features)),
            ),
            constraints=list(constraints),
        )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because max-div's custom distance takes a `numba.njit` function and numba compiles
# no method.
@numba.njit(fastmath={"reassoc", "contract"})
def l1_distance_over_leading_columns(a: np.ndarray, b: np.ndarray, n_columns: int) -> float:
    """Return the L1 distance between the vectors `a` and `b` over their first `n_columns` coordinates."""
    distance = 0.0
    for idx in range(n_columns):
        distance += abs(a[idx] - b[idx])
    return distance
