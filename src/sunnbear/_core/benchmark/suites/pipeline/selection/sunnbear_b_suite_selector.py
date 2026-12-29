"""`SunnbearBSuiteSelector` selects the benchmark suites of the b-series, disjoint from the a-series.

A suite of the b-series is selected for 2 things at once: its own diversity, and its distance to the a-series suite of
the same size. Its objective is the geometric mean, with equal weights, of 2 terms:

1. **the suite's own diversity:** the geometric mean separation of its test problems under the formula-scaled L1
   distance of `FormulaScaledL1Distance`, as in the a-series;
2. **its distance to the a-series suite:** the geometric mean, over its test problems, of each one's formula-scaled L1
   distance to the nearest test problem of the a-series suite of the same size.

The a-series suite is fixed when the b-series suite is selected, so each candidate's distance to it is computed before
the search.

max-div's objectives read distances between selected items only, and the a-series suite is not among the selected
items, so 2 stand-in items represent the a-series suite in the search, which must select both beside the suite's
candidates. The 2 terms use these distances, where
`never_nearest_distance` and `stand_in_pair_distance` are 2 constants that are defined below the table:

| Pair of items | 1st term | 2nd term |
|---|---|---|
| 2 candidates | their formula-scaled L1 distance | `never_nearest_distance` |
| 1 candidate and 1 stand-in | `never_nearest_distance` | the candidate's distance to the a-series suite |
| the 2 stand-ins | `never_nearest_distance` | `stand_in_pair_distance` |

`never_nearest_distance` is larger than any distance between 2 candidates and than any candidate's distance to the
a-series suite, so an item at that distance is never another item's nearest. `stand_in_pair_distance` lies below
every positive distance from a candidate to the a-series suite. So:

- **a candidate's separation** is its distance to the nearest other selected candidate in the 1st term, and its
  distance to the a-series suite in the 2nd, both exact;
- **a stand-in's separation** is `never_nearest_distance` in the 1st term and `stand_in_pair_distance` in the 2nd, so
  the stand-ins add the same 2 constants to every selection, and change no comparison between 2 selections.

A single stand-in would get, as its separation in the 2nd term, the smallest distance to the a-series suite among the
selected candidates, which changes with the selection; with 2 stand-ins, each stand-in's separation in the 2nd term is
`stand_in_pair_distance`.
"""

from collections.abc import Callable, Mapping, Sequence
from types import MappingProxyType

import numba
import numpy as np
from max_div import Constraint, MaxDivProblem, ParallelMaxDivSolverBuilder
from max_div.metrics import DistanceMetric, DiversityMetric, HybridDiversityMetric
from max_div.solver import DistanceStorageType

from sunnbear._core.benchmark.suites.benchmark_suite import SB_B_SERIES
from sunnbear._core.utils.geometric_mean import compute_geometric_mean

from .candidate_pool import CandidatePool
from .edi_bin_mapping import EdiBinMapping
from .formula_scaled_l1_distance import formula_scaled_l1_distance
from .search_time_estimator import SearchTimeConstants, SearchTimeEstimator
from .search_timing import SearchTiming
from .suite_edi_bin_info import SuiteEdiBinInfo
from .suite_selection_details import SuiteSelectionDetails
from .suite_separation_info import SuiteSeparationInfo
from .sunnbear_suite_selector import SunnbearSuiteSelector

# The search selects this many stand-ins for the a-series suite beside the candidates of a suite.
_N_STAND_INS = 2


# ==================================================================================================
#  SunnbearBSuiteSelector
# ==================================================================================================
class SunnbearBSuiteSelector(SunnbearSuiteSelector):
    """A `SunnbearBSuiteSelector` selects the suites of the b-series, disjoint from the suites of the a-series.

    The selector selects the suites of the b-series from the largest down:

    - the largest suite is selected among the candidates outside the a-series suite of the same size;
    - each smaller suite is selected among the members of the next larger suite of the b-series, so the 2 series share
      no test problem at any size.

    Every suite is selected by the objective of this module, with its distances taken to the a-series suite of its own
    size, so each suite is diversified with respect to that suite and diverse in itself.

    A suite of the b-series has the bins of the a-series suite of the same size, because both selectors read the same
    `EdiBinMapping`. Its merged bins are its own: they follow from the candidates of its own search.

    Where a difficulty tier has too few candidates for the largest suites of both series, the a-series' suite, which
    is selected first, takes a quarter of its test problems from that tier, and the b-series' suite gets the tier's
    other candidates. max-div then fills the b-series' suite with candidates of other tiers.
    """

    series = SB_B_SERIES
    # The `SearchTimeEstimator`'s constants were measured at this `n_search_workers` and with max-div 0.23.0. They also
    # hold for max-div 0.24.1, because its searches are as fast. Another number of workers, or a max-div version with
    # another speed, needs new constants.
    n_search_workers = 32
    search_time_estimator = SearchTimeEstimator(
        constants_by_suite_size=MappingProxyType(
            {
                # When the constants for 1024 were measured, max-div stored the distance between 2 candidates with 32
                # bits, and computed the distance to the a-series suite on demand. The search stores the distance
                # between 2 candidates with 16 bits, and max-div is about as fast with 16 bits as with 32.
                1024: SearchTimeConstants(setup_sec=41.0, sec_per_candidate=3.8e-7),
                512: SearchTimeConstants(setup_sec=4.2, sec_per_candidate=8.5e-7),
                256: SearchTimeConstants(setup_sec=4.0, sec_per_candidate=1.4e-6),
                128: SearchTimeConstants(setup_sec=3.7, sec_per_candidate=2.4e-6),
                64: SearchTimeConstants(setup_sec=3.7, sec_per_candidate=4.2e-6),
            }
        )
    )

    def __init__(
        self,
        *,
        a_series_test_problems_per_suite: Sequence[CandidatePool],
        edi_bin_mapping: EdiBinMapping,
        seed: int,
        iterations_per_worker_by_suite_size: Mapping[int, int],
        on_search_start: Callable[[str, float], None] | None = None,
        on_search_finish: Callable[[SearchTiming], None] | None = None,
    ) -> None:
        """Create the selector for a pipeline run with the given suites of the a-series.

        `a_series_test_problems_per_suite` holds the test problems of each a-series suite, 1 pool per suite, with their
        features. It must hold the a-series suite of each size that the selector selects or scores; for a size without
        one, the selector raises `KeyError`. `SunnbearSuiteSelector.__init__` describes the other arguments.
        """
        super().__init__(
            edi_bin_mapping=edi_bin_mapping,
            seed=seed,
            iterations_per_worker_by_suite_size=iterations_per_worker_by_suite_size,
            on_search_start=on_search_start,
            on_search_finish=on_search_finish,
        )
        self.a_series_test_problems_by_suite_size = {
            len(suite_test_problems.feature_matrix.problem_ids): suite_test_problems
            for suite_test_problems in a_series_test_problems_per_suite
        }

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    def compute_diversity_score(self, candidate_pool: CandidatePool) -> float:
        """Return the diversity score of all candidates of `candidate_pool`, by the objective of this module.

        The score is the geometric mean of the candidates' formula-scaled L1 diversity and of their distance to the
        a-series suite that holds as many test problems as `candidate_pool`. It is computed without max-div, so it
        holds no contribution of the stand-ins.

        Raises:
            KeyError: If the a-series has no suite of that size.
        """
        separation_info = SuiteSeparationInfo.from_candidate_pool(candidate_pool)
        return compute_geometric_mean(
            [separation_info.formula_scaled_l1_diversity, self.compute_distance_to_a_series_suite(candidate_pool)]
        )

    def compute_distance_to_a_series_suite(self, candidate_pool: CandidatePool) -> float:
        """Return the 2nd term of the objective for the suite that holds all candidates of `candidate_pool`.

        The term is the geometric mean, over the candidates, of each one's formula-scaled L1 distance to the nearest
        test problem of the a-series suite that holds as many test problems as `candidate_pool`.

        Raises:
            KeyError: If the a-series has no suite of that size.
        """
        suite_size = len(candidate_pool.feature_matrix.problem_ids)
        return compute_geometric_mean(
            self._compute_distances_to_a_series_suite(candidate_pool, suite_size=suite_size).tolist()
        )

    @classmethod
    def count_search_candidates_by_suite_size(
        cls, candidate_pool: CandidatePool, *, largest_suite_size: int
    ) -> dict[int, int]:
        """Return the number of candidates of each search of `select_suite_details`, by suite size.

        The largest suite, of `largest_suite_size`, is searched among the candidates of `candidate_pool` outside the
        a-series suite of that size, and each smaller suite among the members of the next larger suite.
        """
        n_candidates_by_suite_size = super().count_search_candidates_by_suite_size(
            candidate_pool, largest_suite_size=largest_suite_size
        )
        n_candidates_by_suite_size[largest_suite_size] -= largest_suite_size
        return n_candidates_by_suite_size

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _select_largest_suite_details(
        self, series_candidate_pool: CandidatePool, *, size: int
    ) -> SuiteSelectionDetails:
        """Return the selection details of the largest suite of the b-series, of `size`.

        The suite is selected among the candidates of `series_candidate_pool` outside the a-series suite of `size`.

        Raises:
            KeyError: If the a-series has no suite of `size`.
        """
        a_series_problem_id_set = set(self.a_series_test_problems_by_suite_size[size].feature_matrix.problem_ids)
        return self._select_suite_details(
            series_candidate_pool.subset(
                [
                    problem_id
                    for problem_id in series_candidate_pool.feature_matrix.problem_ids
                    if problem_id not in a_series_problem_id_set
                ]
            ),
            size=size,
        )

    def _build_suite_selection_details(
        self, suite_test_problems: CandidatePool, *, edi_bin_info: SuiteEdiBinInfo | None = None
    ) -> SuiteSelectionDetails:
        """Return the selection details of the b-series' suite of `suite_test_problems`.

        The details also hold the suite's distance to the a-series suite of the same size. The suite's separations and
        that distance are computed once, and give its diversity score as `compute_diversity_score` defines it.
        """
        separation_info = SuiteSeparationInfo.from_candidate_pool(suite_test_problems)
        distance_to_a_series_suite = self.compute_distance_to_a_series_suite(suite_test_problems)
        return SuiteSelectionDetails(
            benchmark_suite=self.series.create_suite(suite_test_problems.feature_matrix.problem_ids),
            diversity=compute_geometric_mean([separation_info.formula_scaled_l1_diversity, distance_to_a_series_suite]),
            edi_bin_info=edi_bin_info,
            separation_info=separation_info,
            distance_to_a_series_suite=distance_to_a_series_suite,
        )

    def _compute_distances_to_a_series_suite(self, candidate_pool: CandidatePool, *, suite_size: int) -> np.ndarray:
        """Return each candidate's formula-scaled L1 distance to the nearest test problem of an a-series suite.

        The a-series suite is the one of `suite_size`.

        Raises:
            KeyError: If the a-series has no suite of `suite_size`.
        """
        return self.compute_distances(candidate_pool, self.a_series_test_problems_by_suite_size[suite_size]).min(axis=1)

    def _build_max_div_problem(
        self, candidate_pool: CandidatePool, *, k: int, constraints: Sequence[Constraint]
    ) -> MaxDivProblem:
        """Return the max-div problem of selecting `k` candidates of `candidate_pool` and the 2 stand-ins.

        The problem holds the objective of this module for a suite of `k`, so its distances are taken to the a-series
        suite of `k`. Its items are the candidates, in the rows of `candidate_pool`, and then the 2 stand-ins; 1 more
        constraint beside `constraints` makes the selection hold both stand-ins.

        max-div receives, per item, the vector of `FormulaScaledL1Distance.build_max_div_inputs` with 2 more columns:
        the candidate's distance to the a-series suite, and a flag that is 1 for a stand-in. A stand-in's other columns
        are 0, and no distance reads them.

        Raises:
            KeyError: If the a-series has no suite of `k`.
        """
        n_candidates = len(candidate_pool.feature_matrix.problem_ids)
        candidate_vectors, _ = self.distance_cls.build_max_div_inputs(candidate_pool)
        distances_to_a_series_suite = self._compute_distances_to_a_series_suite(candidate_pool, suite_size=k)

        # --- vectors ----------------------------
        n_candidate_columns = candidate_vectors.shape[1]
        vectors = np.zeros((n_candidates + _N_STAND_INS, n_candidate_columns + 2))
        vectors[:n_candidates, :n_candidate_columns] = candidate_vectors
        vectors[:n_candidates, n_candidate_columns] = distances_to_a_series_suite
        vectors[n_candidates:, n_candidate_columns + 1] = 1.0

        # --- constants --------------------------
        # 10 times the largest of these 2 values lies above every distance between 2 candidates and above every
        # candidate's distance to the a-series suite, whose test problems are not among the candidates.
        never_nearest_distance = 10.0 * max(
            self.distance_cls.compute_distance_upper_bound(candidate_pool),
            float(distances_to_a_series_suite.max()),
        )
        # A candidate at distance 0 from the a-series suite has a separation of 0 in the 2nd term whatever
        # `stand_in_pair_distance` is, so only the positive distances set `stand_in_pair_distance`.
        stand_in_pair_distance = 0.5 * float(
            np.min(
                distances_to_a_series_suite,
                where=distances_to_a_series_suite > 0.0,
                initial=never_nearest_distance,
            )
        )

        # --- distances and objective ------------
        distance_metric_within_b_series = DistanceMetric.custom(
            contrastive_distance_within_b_series,
            label="contrastive_within_b_series",
            params=(
                *self.distance_cls.build_max_div_metric_params(candidate_pool),
                n_candidate_columns + 1,
                never_nearest_distance,
            ),
        )
        distance_metric_to_a_series_suite = DistanceMetric.custom(
            contrastive_distance_to_a_series_suite,
            label="contrastive_to_a_series_suite",
            params=(n_candidate_columns, never_nearest_distance, stand_in_pair_distance),
        )
        return MaxDivProblem.new(
            # max-div takes float32 vectors; the lost precision does not affect the output, which holds the selected
            # candidates, not their vectors.
            vectors,
            k=k + _N_STAND_INS,
            distance_metric=distance_metric_within_b_series,
            diversity_metric=HybridDiversityMetric.geomean_of(
                DiversityMetric.geomean_separation().over(distance_metric_within_b_series),
                DiversityMetric.geomean_separation().over(distance_metric_to_a_series_suite),
            ),
            constraints=[
                *constraints,
                Constraint(
                    int_set=set(range(n_candidates, n_candidates + _N_STAND_INS)),
                    min_count=_N_STAND_INS,
                    max_count=_N_STAND_INS,
                ),
            ],
        )

    def _set_distance_storage(
        self, solver_builder: ParallelMaxDivSolverBuilder, max_div_problem: MaxDivProblem, *, suite_size: int
    ) -> ParallelMaxDivSolverBuilder:
        """Return `solver_builder`, with the storage of both distances set if the search selects the suite of 1024.

        The pool of that search can hold nearly every candidate. For N candidates, a matrix with 16 bits per distance
        takes 2 * N * N bytes.

        With 64 GiB of memory, max-div can store 2 such matrices up to about N = 131,000, and 1 such matrix up to about
        N = 185,000; for a larger pool, it raises an error. A 2nd matrix would lower the largest possible pool, so
        max-div stores only the distance between 2 candidates, which takes long to compute. It computes the distance to
        the a-series suite on demand.

        With 16 bits, max-div rounds each distance slightly; the docstring of `DistanceStorageType` gives the precision.
        """
        if suite_size == 1024:
            diversity_metric = max_div_problem.diversity_metric
            assert isinstance(diversity_metric, HybridDiversityMetric)  # noqa: S101 -- _build_max_div_problem builds one
            # `_build_max_div_problem` passes the 2 metrics to the objective in this order.
            distance_metric_within_b_series, distance_metric_to_a_series_suite = diversity_metric.named_distance_metrics
            return solver_builder.with_distance_storage(
                # `AUTO` applies to no distance, because `per_distance` names both.
                DistanceStorageType.AUTO,
                per_distance={
                    # The distance between 2 candidates is a sum over all features, so it is read from a matrix.
                    distance_metric_within_b_series: DistanceStorageType.FULL_MATRIX_16BIT,
                    # The vectors already hold each candidate's distance to the a-series suite, so the distance of a
                    # pair is a sum of 2 numbers, which is computed on demand.
                    distance_metric_to_a_series_suite: DistanceStorageType.LAZY,
                },
            )
        else:
            return solver_builder


# ==================================================================================================
#  Helpers
# ==================================================================================================
# These 2 functions are module-level, because max-div's custom distance takes a `numba.njit` function and numba
# compiles no method.
@numba.njit(fastmath={"reassoc", "contract"})
def contrastive_distance_within_b_series(
    a: np.ndarray,
    b: np.ndarray,
    n_features: int,
    max_formula_number_length: int,
    formula_similarity_weight: float,
    stand_in_flag_column: int,
    never_nearest_distance: float,
) -> float:
    """Return the distance of the 1st term of the b-series' objective between 2 vectors of its max-div problem.

    The distance is `never_nearest_distance` when `a` or `b` is a stand-in, and the formula-scaled L1 distance of 2
    candidates otherwise. A vector's stand-in flag sits in `stand_in_flag_column`. `n_features`,
    `max_formula_number_length` and `formula_similarity_weight` are the arguments of `formula_scaled_l1_distance` that
    `FormulaScaledL1Distance.build_max_div_metric_params` returns for the candidates.
    """
    if a[stand_in_flag_column] != 0.0 or b[stand_in_flag_column] != 0.0:
        return never_nearest_distance
    else:
        return formula_scaled_l1_distance(a, b, n_features, max_formula_number_length, formula_similarity_weight)


@numba.njit
def contrastive_distance_to_a_series_suite(
    a: np.ndarray,
    b: np.ndarray,
    distance_to_a_series_suite_column: int,
    never_nearest_distance: float,
    stand_in_pair_distance: float,
) -> float:
    """Return the distance of the 2nd term of the b-series' objective between 2 vectors of its max-div problem.

    The distance is:

    - `stand_in_pair_distance` for the 2 stand-ins;
    - the candidate's distance to the a-series suite for 1 candidate and 1 stand-in: the sum of the 2 vectors' values
      in `distance_to_a_series_suite_column`, where a stand-in holds 0;
    - `never_nearest_distance` for 2 candidates.

    A vector's stand-in flag sits in the column after `distance_to_a_series_suite_column`.
    """
    is_a_stand_in = a[distance_to_a_series_suite_column + 1] != 0.0
    is_b_stand_in = b[distance_to_a_series_suite_column + 1] != 0.0
    if is_a_stand_in and is_b_stand_in:
        return stand_in_pair_distance
    elif is_a_stand_in or is_b_stand_in:
        return a[distance_to_a_series_suite_column] + b[distance_to_a_series_suite_column]
    else:
        return never_nearest_distance
