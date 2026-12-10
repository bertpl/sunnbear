"""`SunnbearASuiteSelector` selects the benchmark suites of the a-series.

Its objective is the geometric mean separation under the formula-scaled L1 distance of `FormulaScaledL1Distance`: the
L1 distance between the scaled feature vectors, made smaller for 2 test problems of related formulas. In the scaled
feature vectors, every feature block has a mean pairwise L1 distance of 1.

A selected candidate's separation is its distance to the nearest other selected candidate.

The geometric mean weighs every selected candidate's separation equally. A statistic that weighs the smallest
separations more would let the bins whose candidates lie closest together decide the selection.
"""

from collections.abc import Sequence

from max_div import Constraint, MaxDivProblem
from max_div.metrics import DiversityMetric

from sunnbear._core.benchmark.suites.benchmark_suite import SB_A_SERIES

from .candidate_pool import CandidatePool
from .formula_scaled_l1_distance import FormulaScaledL1Distance
from .search_time_estimator import SearchTimeEstimator
from .sunnbear_suite_selector import SunnbearSuiteSelector


# ==================================================================================================
#  SunnbearASuiteSelector
# ==================================================================================================
class SunnbearASuiteSelector(SunnbearSuiteSelector):
    """A `SunnbearASuiteSelector` selects the suites of the a-series, the largest one from all candidates."""

    series = SB_A_SERIES
    # The estimator's constants were measured with these workers, so a change to `n_search_workers` needs new constants.
    # At the a-series' pool sizes, the time of an iteration is about proportional to the number of candidates.
    n_search_workers = 32
    search_time_estimator = SearchTimeEstimator(
        sec_per_iteration_at_zero_candidates=0.0, sec_per_iteration_per_pool_candidate=1.3e-7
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
        vectors, distance_metric = FormulaScaledL1Distance.build_max_div_inputs(candidate_pool)
        return MaxDivProblem.new(
            # max-div takes float32 vectors; the lost precision does not affect the output, which holds the selected
            # candidates, not their vectors.
            vectors,
            k=k,
            distance_metric=distance_metric,
            diversity_metric=DiversityMetric.geomean_separation(),
            constraints=list(constraints),
        )
