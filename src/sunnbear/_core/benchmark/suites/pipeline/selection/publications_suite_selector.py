"""`PublicationsSuiteSelector` selects the benchmark suites of the pub-series, from the published test problems.

Its objective is the geometric mean, with equal weights, of the geometric mean separation under each of 2 distances,
where a selected candidate's separation is its distance to the nearest other selected candidate:

- the L1 distance between the scaled feature vectors, in which every feature block has a mean pairwise L1 distance
  of 1;
- the distance between the log2 of the EDIs, so that 2 EDIs compare by their ratio; this distance makes the search
  spread the selected EDIs over the range of difficulties.

The geometric mean weighs every selected candidate's separation equally. A statistic that weighs the smallest
separations more would let the range of difficulties whose candidates lie closest together decide the selection.
"""

import math
from collections.abc import Sequence
from types import MappingProxyType

import numba
import numpy as np
from max_div import Constraint, MaxDivProblem
from max_div.metrics import DistanceMetric, DiversityMetric, HybridDiversityMetric

from sunnbear._core.benchmark.suites.benchmark_suite import PUB_SERIES
from sunnbear._core.problems.catalog.c01_published_test_problems import PublishedTestProblems

from .candidate_pool import CandidatePool
from .search_time_estimator import SearchTimeConstants, SearchTimeEstimator
from .suite_selection_details import SuiteSelectionDetails
from .suite_selector import SuiteSelector


# ==================================================================================================
#  PublicationsSuiteSelector
# ==================================================================================================
class PublicationsSuiteSelector(SuiteSelector):
    """A `PublicationsSuiteSelector` selects the suites of the pub-series, only from the candidates of category 1.

    The series has no constraints, because category 1 holds too few candidates of the harder difficulty tiers to
    spread the series' largest suite evenly over the range of difficulties. Its suites are selected independently of
    the a-series and the b-series, so they may share test problems with both.
    """

    series = PUB_SERIES
    # The `SearchTimeEstimator`'s constants were measured at this `n_search_workers` and with max-div 0.23.0, so a
    # change to either needs new constants.
    n_search_workers = 32
    search_time_estimator = SearchTimeEstimator(
        constants_by_suite_size=MappingProxyType(
            {
                # The pool for size 512 grows with category 1, but stays far below the size at which max-div's distance
                # matrices no longer fit in memory, so 1 value holds for it.
                512: SearchTimeConstants(
                    setup_sec=3.7,
                    sec_per_worker_iteration_per_candidate_by_max_n_candidates=MappingProxyType({math.inf: 6.4e-7}),
                ),
                256: SearchTimeConstants(
                    setup_sec=3.5,
                    sec_per_worker_iteration_per_candidate_by_max_n_candidates=MappingProxyType({math.inf: 1.3e-6}),
                ),
                128: SearchTimeConstants(
                    setup_sec=3.5,
                    sec_per_worker_iteration_per_candidate_by_max_n_candidates=MappingProxyType({math.inf: 2.2e-6}),
                ),
                64: SearchTimeConstants(
                    setup_sec=3.6,
                    sec_per_worker_iteration_per_candidate_by_max_n_candidates=MappingProxyType({math.inf: 3.6e-6}),
                ),
            }
        )
    )

    @classmethod
    def build_series_candidate_pool(cls, candidate_pool: CandidatePool) -> CandidatePool:
        """Return the pool of the candidates whose formulas belong to category 1, the published test problems.

        A formula belongs to category 1 when it lies at any depth below category 1, as `FormulaCategory.is_ancestor_of`
        decides, so the pool also holds the candidates of its subcategories.
        """
        return candidate_pool.subset(
            [
                problem_id
                for problem_id in candidate_pool.feature_matrix.problem_ids
                if PublishedTestProblems.is_ancestor_of(problem_id.formula_number)
            ]
        )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _select_suite_details(self, candidate_pool: CandidatePool, *, size: int) -> SuiteSelectionDetails:
        """Return the selection details of the pub-series' suite of `size`, selected without constraints."""
        suite_test_problems = candidate_pool.subset(
            self.select_diverse_problem_ids(candidate_pool, selection_size=size)
        )
        return self._build_suite_selection_details(suite_test_problems)

    def _build_max_div_problem(
        self, candidate_pool: CandidatePool, *, k: int, constraints: Sequence[Constraint]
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
