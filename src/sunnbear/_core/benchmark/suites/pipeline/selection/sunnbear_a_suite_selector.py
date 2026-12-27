"""`SunnbearASuiteSelector` selects the benchmark suites of the a-series.

Its objective is the geometric mean separation under the formula-scaled L1 distance of `FormulaScaledL1Distance`: the
L1 distance between the scaled feature vectors, made smaller for 2 test problems of related formulas. In the scaled
feature vectors, every feature block has a mean pairwise L1 distance of 1.

A selected candidate's separation is its distance to the nearest other selected candidate.

The geometric mean weighs every selected candidate's separation equally. A statistic that weighs the smallest
separations more would let the bins whose candidates lie closest together decide the selection.
"""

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
                # For size 1024, `sec_per_worker_iteration` is set by hand between the 9.9e-3 measured on a pool of
                # 63,000 candidates and the 1.45e-2 that this measurement gives for 92,000 candidates, in proportion
                # to their number. A search on the larger pool then takes longer than modeled, but loses fewer
                # iterations.
                1024: SearchTimeConstants(setup_sec=37.0, sec_per_worker_iteration=1.1e-2),
                512: SearchTimeConstants(setup_sec=3.8, sec_per_worker_iteration=5.9e-4),
                256: SearchTimeConstants(setup_sec=3.6, sec_per_worker_iteration=4.9e-4),
                128: SearchTimeConstants(setup_sec=3.5, sec_per_worker_iteration=4.4e-4),
                64: SearchTimeConstants(setup_sec=3.6, sec_per_worker_iteration=3.9e-4),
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
