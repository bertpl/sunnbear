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

from max_div import Constraint, MaxDivProblem, ParallelMaxDivSolverBuilder
from max_div.metrics import DiversityMetric
from max_div.solver import DistanceStorageType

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
    n_search_workers = 32
    search_time_estimator = SearchTimeEstimator(
        constants_by_suite_size=MappingProxyType(
            {
                1024: SearchTimeConstants(setup_sec=96.0, sec_per_candidate=1.2e-7),
                512: SearchTimeConstants(setup_sec=7.5, sec_per_candidate=6.2e-7),
                256: SearchTimeConstants(setup_sec=7.4, sec_per_candidate=1.0e-6),
                128: SearchTimeConstants(setup_sec=7.4, sec_per_candidate=1.8e-6),
                64: SearchTimeConstants(setup_sec=7.3, sec_per_candidate=3.2e-6),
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

    def _set_distance_storage(
        self, solver_builder: ParallelMaxDivSolverBuilder, max_div_problem: MaxDivProblem, *, suite_size: int
    ) -> ParallelMaxDivSolverBuilder:
        """Return `solver_builder`, with 16-bit distance storage set if the search selects the suite of 1024.

        The pool of that search can hold every candidate. For N candidates, a matrix with 16 bits per distance takes
        2 * N * N bytes. max-div raises an error if that exceeds the machine's memory: with 64 GiB, above about
        N = 185,000.

        Without this setting, max-div stores the distances in a 32-bit matrix only up to about N = 93,000 on such a
        machine. For a larger pool, max-div computes the distances on demand, which is slower.

        With 16 bits, max-div rounds each distance slightly; the docstring of `DistanceStorageType` gives the precision.
        """
        if suite_size == 1024:
            return solver_builder.with_distance_storage(DistanceStorageType.FULL_MATRIX_16BIT)
        else:
            return solver_builder
