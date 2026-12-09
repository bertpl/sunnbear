"""These tests check `FormulaScaledL1Distance`, the distance of the objective of the a-series and the b-series:

- max-div's vectors hold each candidate's features, its formula number padded with 0, and the number's length;
- the distance outside max-div is the L1 distance between the features times the formula scale factor, which follows
  from the formula similarity of the taxonomy;
- the numba function that max-div calls gives the same distance as the computation outside max-div;
- the numba function's formula similarity equals the taxonomy's for every 2 formulas of the catalog.
"""

import itertools

import numpy as np
import pytest

from sunnbear._core.benchmark.suites.pipeline.diversity_features import FeatureMatrix
from sunnbear._core.benchmark.suites.pipeline.selection import (
    FORMULA_SIMILARITY_WEIGHT,
    CandidatePool,
    FormulaScaledL1Distance,
)
from sunnbear._core.benchmark.suites.pipeline.selection.formula_scaled_l1_distance import formula_scaled_l1_distance
from sunnbear._core.problems.core import FormulaRegistry, ProblemId
from sunnbear._core.problems.core.taxonomy import FormulaTaxonomyNode


def _example_pool(formula_ids: list[str], *, seed: int = 2, n_features: int = 3) -> CandidatePool:
    """Return a pool of 1 candidate per formula id of `formula_ids`, such as ``f1.2.3``, with random features."""
    rng = np.random.default_rng(seed=seed)
    problem_ids = tuple(
        ProblemId.from_string(f"{formula_id}[p={idx + 1}]") for idx, formula_id in enumerate(formula_ids)
    )
    return CandidatePool(
        feature_matrix=FeatureMatrix(problem_ids=problem_ids, values=rng.random((len(formula_ids), n_features))),
        edis=np.full(len(formula_ids), 5.0),
        n_bisection_fevals=40,
    )


def test_the_max_div_vectors_hold_the_features_the_padded_formula_number_and_its_length():
    """A candidate of formula 1.2.3 and one of formula 99.1, with 2 features each, get vectors of 6 columns: the 2
    features, the formula number padded with 0 to 3 elements, and the number's length."""
    # --- arrange ----------------------
    pool = _example_pool(["f1.2.3", "f99.1"], n_features=2)

    # --- act --------------------------
    vectors = FormulaScaledL1Distance.build_max_div_vectors(pool)

    # --- assert -----------------------
    np.testing.assert_array_equal(vectors[:, :2], pool.feature_matrix.values)
    np.testing.assert_array_equal(vectors[:, 2:], [[1, 2, 3, 3], [99, 1, 0, 2]])


def test_the_distance_is_the_l1_distance_times_the_formula_scale_factor():
    """Between 3 candidates and 2 others, each distance is the L1 distance between the features, divided by 1 plus the
    weight times the formula similarity: 1 for the same formula, 0.5 for f1.2.3 with f1.2.4.5, 0 across categories."""
    # --- arrange ----------------------
    pool = _example_pool(["f1.2.3", "f1.2.3", "f2.1.1"], seed=3)
    other_candidate_pool = _example_pool(["f1.2.3", "f1.2.4.5"], seed=4)
    similarities = np.array([[1.0, 0.5], [1.0, 0.5], [0.0, 0.0]])

    # --- act --------------------------
    l1_distances = FormulaScaledL1Distance.compute_l1_distances(pool, other_candidate_pool)
    scale_factors = FormulaScaledL1Distance.compute_formula_scale_factors(pool, other_candidate_pool)
    distances = FormulaScaledL1Distance.compute_formula_scaled_l1_distances(pool, other_candidate_pool)

    # --- assert -----------------------
    features, other_features = pool.feature_matrix.values, other_candidate_pool.feature_matrix.values
    l1_distances_expected = [[np.abs(row - other_row).sum() for other_row in other_features] for row in features]
    np.testing.assert_allclose(l1_distances, l1_distances_expected, rtol=1e-12)
    np.testing.assert_allclose(scale_factors, 1 / (1 + FORMULA_SIMILARITY_WEIGHT * similarities), rtol=1e-12)
    np.testing.assert_allclose(distances, l1_distances * scale_factors, rtol=1e-12)


def test_the_l1_distances_of_more_rows_than_1_chunk_match_the_distances_row_by_row():
    """The L1 distances from 600 candidates, more than the 256 rows of 1 chunk, to 5 others equal the distances
    computed in 1 array, without chunks."""
    # --- arrange ----------------------
    pool = _example_pool(["f99.1"] * 600, seed=5)
    other_candidate_pool = _example_pool(["f99.2"] * 5, seed=6)

    # --- act --------------------------
    l1_distances = FormulaScaledL1Distance.compute_l1_distances(pool, other_candidate_pool)

    # --- assert -----------------------
    features, other_features = pool.feature_matrix.values, other_candidate_pool.feature_matrix.values
    np.testing.assert_allclose(l1_distances, np.abs(features[:, None, :] - other_features[None, :, :]).sum(axis=2))


def test_the_numba_function_gives_the_distance_that_is_computed_outside_max_div():
    """For every 2 candidates of a pool with formulas of 4 depths, the function that max-div calls on 2 vectors gives
    the distance of `compute_formula_scaled_l1_distances`."""
    # --- arrange ----------------------
    pool = _example_pool(["f1.2.3", "f1.2.3", "f1.2.4.5", "f1.2.4.6", "f1.3.1.1.1", "f2.1.1", "f99.1"], seed=7)
    vectors = FormulaScaledL1Distance.build_max_div_vectors(pool)
    n_features = pool.feature_matrix.values.shape[1]
    max_formula_number_length = max(len(problem_id.formula_number) for problem_id in pool.feature_matrix.problem_ids)

    # --- act --------------------------
    distances = np.array(
        [
            [
                formula_scaled_l1_distance(a, b, n_features, max_formula_number_length, FORMULA_SIMILARITY_WEIGHT)
                for b in vectors
            ]
            for a in vectors
        ]
    )

    # --- assert -----------------------
    np.testing.assert_allclose(
        distances, FormulaScaledL1Distance.compute_formula_scaled_l1_distances(pool, pool), rtol=1e-12
    )
    assert FormulaScaledL1Distance.build_max_div_metric(pool) is not None


def test_the_numba_function_and_the_taxonomy_agree_on_the_similarity_of_every_2_formulas_of_the_catalog():
    """For every 2 formulas of the catalog, 2 vectors with features at an L1 distance of 1 get the distance
    `1 / (1 + weight * similarity)` from the numba function, with the taxonomy's similarity."""
    # --- arrange ----------------------
    formula_numbers = sorted({type(formula).number for formula in FormulaRegistry.formulas()})
    pool = _example_pool([f"f{FormulaTaxonomyNode.format_number(number)}" for number in formula_numbers], n_features=1)
    max_formula_number_length = max(len(formula_number) for formula_number in formula_numbers)
    vectors = dict(zip(formula_numbers, FormulaScaledL1Distance.build_max_div_vectors(pool), strict=True))
    for vector in vectors.values():
        vector[0] = 0.0
    feature_shift = np.zeros(vectors[formula_numbers[0]].shape)
    feature_shift[0] = 1.0

    # --- act / assert -----------------
    for formula_number, other_formula_number in itertools.combinations_with_replacement(formula_numbers, 2):
        similarity = FormulaTaxonomyNode.compute_formula_similarity(formula_number, other_formula_number)
        distance = formula_scaled_l1_distance(
            vectors[formula_number],
            vectors[other_formula_number] + feature_shift,
            1,
            max_formula_number_length,
            FORMULA_SIMILARITY_WEIGHT,
        )
        assert distance == pytest.approx(1 / (1 + FORMULA_SIMILARITY_WEIGHT * similarity), rel=1e-12)
