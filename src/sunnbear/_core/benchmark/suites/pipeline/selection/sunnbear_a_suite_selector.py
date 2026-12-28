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
from max_div.solver import DistanceStorageType

from sunnbear._core.benchmark.suites.benchmark_suite import SB_A_SERIES

from .candidate_pool import CandidatePool
from .search_time_estimator import (
    SearchTimeConstants,
    SearchTimeConstantsByPoolSize,
    SearchTimeEstimator,
)
from .sunnbear_suite_selector import SunnbearSuiteSelector


# ==================================================================================================
#  SunnbearASuiteSelector
# ==================================================================================================
class SunnbearASuiteSelector(SunnbearSuiteSelector):
    """A `SunnbearASuiteSelector` selects the suites of the a-series, the largest one from all candidates."""

    series = SB_A_SERIES
    # The `SearchTimeEstimator`'s constants were measured at this `n_search_workers` and with max-div 0.23.0. They also
    # hold for max-div 0.24.0, the minimal version that sunnbear requires, because its searches are as fast. Another
    # number of workers, or a max-div version with another speed, needs new constants.
    n_search_workers = 32
    search_time_estimator = SearchTimeEstimator(
        constants_by_suite_size=MappingProxyType(
            {
                # The constants for 1024 were measured with 32 bits per stored distance. The search stores 16 bits per
                # distance, and max-div is about as fast with 16 bits as with 32.
                1024: SearchTimeConstantsByPoolSize(SearchTimeConstants(setup_sec=37.0, sec_per_candidate=1.6e-7)),
                512: SearchTimeConstantsByPoolSize(SearchTimeConstants(setup_sec=3.8, sec_per_candidate=5.8e-7)),
                256: SearchTimeConstantsByPoolSize(SearchTimeConstants(setup_sec=3.6, sec_per_candidate=9.6e-7)),
                128: SearchTimeConstantsByPoolSize(SearchTimeConstants(setup_sec=3.5, sec_per_candidate=1.7e-6)),
                64: SearchTimeConstantsByPoolSize(SearchTimeConstants(setup_sec=3.6, sec_per_candidate=3.0e-6)),
            }
        )
    )
    # For N candidates, a matrix with 16 bits per distance takes 2 * N * N bytes. max-div raises an error if that
    # exceeds the machine's memory: with 64 GiB, above about N = 185,000.
    #
    # Without this setting, max-div stores the distances in a 32-bit matrix only while that matrix takes at most half of
    # the memory: with 64 GiB, up to about N = 93,000. For a larger pool, max-div computes the distances on demand,
    # which is slower.
    #
    # With 16 bits, max-div rounds each distance slightly; the docstring of `DistanceStorageType` gives the precision.
    distance_storage_type_by_suite_size = MappingProxyType({1024: DistanceStorageType.FULL_MATRIX_16BIT})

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
