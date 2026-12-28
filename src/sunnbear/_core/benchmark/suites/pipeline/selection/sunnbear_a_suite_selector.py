"""`SunnbearASuiteSelector` selects the benchmark suites of the a-series.

Its objective is the geometric mean separation under the formula-scaled L1 distance of `FormulaScaledL1Distance`: the
L1 distance between the scaled feature vectors, made smaller for 2 test problems of related formulas. In the scaled
feature vectors, every feature block has a mean pairwise L1 distance of 1.

A selected candidate's separation is its distance to the nearest other selected candidate.

The geometric mean weighs every selected candidate's separation equally. A statistic that weighs the smallest
separations more would let the bins whose candidates lie closest together decide the selection.
"""

import math
from collections.abc import Sequence
from types import MappingProxyType

from max_div import Constraint, MaxDivProblem
from max_div.metrics import DiversityMetric

from sunnbear._core.benchmark.suites.benchmark_suite import SB_A_SERIES

from .candidate_pool import CandidatePool
from .search_time_estimator import SearchTimeConstants, SearchTimeEstimator
from .sunnbear_suite_selector import SunnbearSuiteSelector


# ==================================================================================================
#  SunnbearASuiteSelector
# ==================================================================================================
class SunnbearASuiteSelector(SunnbearSuiteSelector):
    """A `SunnbearASuiteSelector` selects the suites of the a-series, the largest one from all candidates."""

    series = SB_A_SERIES
    # The `SearchTimeEstimator`'s constants were measured at this `n_search_workers` and with max-div 0.23.0, so a
    # change to either needs new constants.
    n_search_workers = 32
    search_time_estimator = SearchTimeEstimator(
        constants_by_suite_size=MappingProxyType(
            {
                # max-div stores the distances of a pool of N candidates in a matrix of N * N values of 4 bytes, while
                # the matrix takes at most half of the machine's 64 GiB: up to about N = 93,000.
                1024: SearchTimeConstants(
                    setup_sec=37.0,
                    sec_per_worker_iteration_per_candidate_by_max_n_candidates=MappingProxyType(
                        {93_000: 1.6e-7, math.inf: 4.6e-7}
                    ),
                ),
                512: SearchTimeConstants(
                    setup_sec=3.8,
                    sec_per_worker_iteration_per_candidate_by_max_n_candidates=MappingProxyType({math.inf: 5.8e-7}),
                ),
                256: SearchTimeConstants(
                    setup_sec=3.6,
                    sec_per_worker_iteration_per_candidate_by_max_n_candidates=MappingProxyType({math.inf: 9.6e-7}),
                ),
                128: SearchTimeConstants(
                    setup_sec=3.5,
                    sec_per_worker_iteration_per_candidate_by_max_n_candidates=MappingProxyType({math.inf: 1.7e-6}),
                ),
                64: SearchTimeConstants(
                    setup_sec=3.6,
                    sec_per_worker_iteration_per_candidate_by_max_n_candidates=MappingProxyType({math.inf: 3.0e-6}),
                ),
            }
        )
    )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _build_max_div_problem(
        self, candidate_pool: CandidatePool, *, k: int, constraints: Sequence[Constraint]
    ) -> MaxDivProblem:
        """Return the max-div problem of selecting `k` candidates of `candidate_pool` under `constraints`.

        The problem holds the objective of this module.
        """
        vectors, distance_metric = self.distance_cls.build_max_div_inputs(candidate_pool)
        return MaxDivProblem.new(
            # max-div takes float32 vectors; the lost precision does not affect the output, which holds the selected
            # candidates, not their vectors.
            vectors,
            k=k,
            distance_metric=distance_metric,
            diversity_metric=DiversityMetric.geomean_separation(),
            constraints=list(constraints),
        )
