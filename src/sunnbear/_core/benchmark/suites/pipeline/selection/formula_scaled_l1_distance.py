"""`FormulaScaledL1Distance` is the distance between 2 test problems in the objective of the a-series and the b-series.

The distance is the L1 distance between the 2 scaled feature vectors, times a formula scale factor that is smaller
the more closely the formulas of the 2 test problems are related:

- **the formula similarity** of 2 formulas, from 0 to 1, comes from `FormulaTaxonomyNode.compute_formula_similarity`;
- **the formula scale factor** is `exp(-FORMULA_SIMILARITY_WEIGHT * formula_similarity)`.

So 2 test problems of related formulas lie closer together under this distance than under the plain L1 distance. A
selection that maximizes, under this distance, each selected test problem's distance to its nearest other one therefore
prefers test problems of unrelated formulas among those whose features lie close together.

The factor only shifts a preference: it sets no limit on the number of test problems per formula, and it changes no
selection where every 2 candidates have the same formula similarity, such as when all of them share 1 formula.

The distance need not obey the triangle inequality, which max-div does not require of a custom distance.
"""

import math

import numba
import numpy as np
from max_div.metrics import DistanceMetric

from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode

from .candidate_pool import CandidatePool

# With this weight, 2 test problems of the same formula have a formula scale factor of 1/e, so their features must lie
# e times as far apart, about 2.72 times, to get the same distance as 2 test problems of unrelated formulas.
FORMULA_SIMILARITY_WEIGHT = 1.0

# The cross distances are computed for this many rows at a time, to bound the memory of the intermediate array.
_N_ROWS_PER_CHUNK = 256


# ==================================================================================================
#  FormulaScaledL1Distance
# ==================================================================================================
class FormulaScaledL1Distance:
    """`FormulaScaledL1Distance` computes the formula-scaled L1 distance, inside max-div and outside it.

    Inside max-div, a distance reads only the 2 vectors of its test problems. `build_max_div_inputs` therefore appends
    each test problem's formula number to its feature vector, and gives the distance that reads those columns.

    `compute_formula_scaled_l1_distances` gives the same distances outside max-div, for any 2 sets of test problems,
    and `compute_l1_distances` gives their L1 distances without the formula scale factor.
    """

    # --------------------------------------------------------------------------
    #  Inside max-div
    # --------------------------------------------------------------------------
    @classmethod
    def build_max_div_inputs(cls, candidate_pool: CandidatePool) -> tuple[np.ndarray, DistanceMetric]:
        """Return the vectors that max-div receives for `candidate_pool`, and the max-div metric that reads them.

        Each vector holds, in this order:

        - the candidate's scaled features;
        - the elements of its formula number, padded with 0 to the length of the pool's longest formula number;
        - the length of its formula number.

        Every element of a formula number is 1 or more, so a 0 marks the padding. max-div stores the vectors as
        float32, which holds every element and length of a formula number exactly, so the metric compares them exactly.
        """
        formula_numbers = [problem_id.formula_number for problem_id in candidate_pool.feature_matrix.problem_ids]
        _, max_formula_number_length, _ = metric_params = cls.build_max_div_metric_params(candidate_pool)
        formula_number_columns = np.zeros((len(formula_numbers), max_formula_number_length + 1))
        for row, formula_number in enumerate(formula_numbers):
            formula_number_columns[row, : len(formula_number)] = formula_number
            formula_number_columns[row, max_formula_number_length] = len(formula_number)
        distance_metric = DistanceMetric.custom(
            formula_scaled_l1_distance, label="formula_scaled_l1", params=metric_params
        )
        return np.hstack([candidate_pool.feature_matrix.values, formula_number_columns]), distance_metric

    @staticmethod
    def build_max_div_metric_params(candidate_pool: CandidatePool) -> tuple[int, int, float]:
        """Return the arguments of `formula_scaled_l1_distance` after its 2 vectors, for `candidate_pool`.

        They are the number of features, the length of the pool's longest formula number, and
        `FORMULA_SIMILARITY_WEIGHT`. A distance that calls `formula_scaled_l1_distance` on the vectors of
        `build_max_div_inputs` passes these 3 arguments on to it.
        """
        max_formula_number_length = max(
            len(problem_id.formula_number) for problem_id in candidate_pool.feature_matrix.problem_ids
        )
        return candidate_pool.feature_matrix.values.shape[1], max_formula_number_length, FORMULA_SIMILARITY_WEIGHT

    # --------------------------------------------------------------------------
    #  Outside max-div
    # --------------------------------------------------------------------------
    @classmethod
    def compute_formula_scaled_l1_distances(
        cls, candidate_pool: CandidatePool, other_candidate_pool: CandidatePool
    ) -> np.ndarray:
        """Return the formula-scaled L1 distance from each candidate of `candidate_pool` to each of the other pool.

        Row `i` and column `j` hold the distance between candidate `i` of `candidate_pool` and candidate `j` of
        `other_candidate_pool`.
        """
        return cls.compute_l1_distances(candidate_pool, other_candidate_pool) * cls.compute_formula_scale_factors(
            candidate_pool, other_candidate_pool
        )

    @staticmethod
    def compute_distance_upper_bound(candidate_pool: CandidatePool) -> float:
        """Return an upper bound on the formula-scaled L1 distance between any 2 candidates of `candidate_pool`.

        The bound is the sum of the ranges of the candidates' features, because a formula scale factor is at most 1.
        """
        features = candidate_pool.feature_matrix.values
        return float((features.max(axis=0) - features.min(axis=0)).sum())

    @staticmethod
    def compute_l1_distances(candidate_pool: CandidatePool, other_candidate_pool: CandidatePool) -> np.ndarray:
        """Return the L1 distance between the features of each candidate of `candidate_pool` and each of the other pool.

        Row `i` and column `j` hold the distance between candidate `i` of `candidate_pool` and candidate `j` of
        `other_candidate_pool`.
        """
        features, other_features = candidate_pool.feature_matrix.values, other_candidate_pool.feature_matrix.values
        distances = np.empty((len(features), len(other_features)))
        for chunk_start in range(0, len(features), _N_ROWS_PER_CHUNK):
            chunk = features[chunk_start : chunk_start + _N_ROWS_PER_CHUNK]
            distances[chunk_start : chunk_start + _N_ROWS_PER_CHUNK] = np.abs(
                chunk[:, np.newaxis, :] - other_features[np.newaxis, :, :]
            ).sum(axis=2)
        return distances

    @staticmethod
    def compute_formula_scale_factors(candidate_pool: CandidatePool, other_candidate_pool: CandidatePool) -> np.ndarray:
        """Return the formula scale factor of each candidate of `candidate_pool` with each candidate of the other pool.

        Row `i` and column `j` hold the factor of candidate `i` of `candidate_pool` and candidate `j` of
        `other_candidate_pool`. Each factor is `exp(-FORMULA_SIMILARITY_WEIGHT * formula_similarity)`, with the
        formula similarity of `FormulaTaxonomyNode.compute_formula_similarity`.
        """
        formula_numbers = [problem_id.formula_number for problem_id in candidate_pool.feature_matrix.problem_ids]
        other_formula_numbers = [
            problem_id.formula_number for problem_id in other_candidate_pool.feature_matrix.problem_ids
        ]
        unique_formula_numbers = sorted(set(formula_numbers))
        unique_other_formula_numbers = sorted(set(other_formula_numbers))
        similarities = np.array(
            [
                [
                    FormulaTaxonomyNode.compute_formula_similarity(formula_number, other_formula_number)
                    for other_formula_number in unique_other_formula_numbers
                ]
                for formula_number in unique_formula_numbers
            ]
        )
        rows = [unique_formula_numbers.index(formula_number) for formula_number in formula_numbers]
        columns = [
            unique_other_formula_numbers.index(other_formula_number) for other_formula_number in other_formula_numbers
        ]
        return np.exp(-FORMULA_SIMILARITY_WEIGHT * similarities[np.ix_(rows, columns)])


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because max-div's custom distance takes a `numba.njit` function and numba compiles
# no method.
@numba.njit(fastmath={"reassoc", "contract"})
def formula_scaled_l1_distance(
    a: np.ndarray, b: np.ndarray, n_features: int, max_formula_number_length: int, formula_similarity_weight: float
) -> float:
    """Return the formula-scaled L1 distance between 2 vectors of `FormulaScaledL1Distance.build_max_div_inputs`.

    The function cannot call the taxonomy, so it computes the formula similarity of
    `FormulaTaxonomyNode.compute_formula_similarity` from the formula number columns of the 2 vectors: the number of
    leading elements that both vectors share, up to the first padding 0, divided by the length of the longer formula
    number, which each vector holds right after its formula number's elements, at index
    `n_features + max_formula_number_length`.
    """
    l1_distance = 0.0
    for idx in range(n_features):
        l1_distance += abs(a[idx] - b[idx])
    n_shared_elements = 0
    for idx in range(n_features, n_features + max_formula_number_length):
        if a[idx] != b[idx] or a[idx] == 0.0:
            break
        n_shared_elements += 1
    longer_formula_number_length = max(
        a[n_features + max_formula_number_length], b[n_features + max_formula_number_length]
    )
    return l1_distance * math.exp(-formula_similarity_weight * n_shared_elements / longer_formula_number_length)
