"""These tests check `SuiteSeparationInfo`, which holds each test problem's distance to the nearest other one:

- the separations follow the L1 distance and the formula-scaled L1 distance, and the diversities are their geometric
  means;
- a set with 2 test problems at distance 0 has a diversity of 0;
- a set of fewer than 2 test problems is refused;
- an info read back from its JSON values equals the original.
"""

import numpy as np
import pytest

from sunnbear._core.benchmark.suites.pipeline.diversity_features import FeatureMatrix
from sunnbear._core.benchmark.suites.pipeline.selection import CandidatePool, SuiteSeparationInfo
from tests.benchmark.suites.pipeline.example_states import example_problem_ids_of_formulas


def _example_pool(formula_ids: list[str], features: list[float]) -> CandidatePool:
    """Return a pool of 1 candidate per formula id of `formula_ids`, each with 1 feature of `features`."""
    problem_ids = example_problem_ids_of_formulas(formula_ids)
    return CandidatePool(
        feature_matrix=FeatureMatrix(problem_ids=problem_ids, values=np.array(features)[:, np.newaxis]),
        edis=np.full(len(formula_ids), 5.0),
        n_bisection_fevals=40,
    )


def test_the_separations_follow_both_distances_and_the_diversities_are_their_geometric_means():
    """The 4 test problems lie at 0, 1, 3 and 7 on 1 feature; the first 2 share a formula, and the others are of 2 other
    categories.

    Their L1 separations are 1, 1, 2 and 4. Under the formula-scaled L1 distance, the first 2 lie at 1/e from each
    other, so the separations are 1/e, 1/e, 2 and 4."""
    # --- arrange ----------------------
    pool = _example_pool(["f1.2.3", "f1.2.3", "f2.1.1", "f99.1"], [0.0, 1.0, 3.0, 7.0])

    # --- act --------------------------
    separation_info = SuiteSeparationInfo.from_candidate_pool(pool)

    # --- assert -----------------------
    assert separation_info.l1_separations == (1.0, 1.0, 2.0, 4.0)
    assert separation_info.formula_scaled_l1_separations == pytest.approx((np.exp(-1), np.exp(-1), 2.0, 4.0), rel=1e-12)
    assert separation_info.l1_diversity == pytest.approx(8 ** (1 / 4), rel=1e-12)
    assert separation_info.formula_scaled_l1_diversity == pytest.approx((8 * np.exp(-2)) ** (1 / 4), rel=1e-12)


def test_2_test_problems_at_distance_0_give_a_diversity_of_0():
    """Of 3 test problems, 2 share their feature value, so their separations are 0, and so are both diversities."""
    # --- act --------------------------
    separation_info = SuiteSeparationInfo.from_candidate_pool(_example_pool(["f99.1"] * 3, [0.0, 0.0, 2.0]))

    # --- assert -----------------------
    assert separation_info.l1_separations == (0.0, 0.0, 2.0)
    assert (separation_info.l1_diversity, separation_info.formula_scaled_l1_diversity) == (0.0, 0.0)


def test_fewer_than_2_test_problems_are_refused():
    """A single test problem has no nearest other one."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"^Separations need 2 or more test problems; the pool holds 1\.$"):
        SuiteSeparationInfo.from_candidate_pool(_example_pool(["f99.1"], [0.0]))


def test_an_info_read_back_from_its_json_values_equals_the_original():
    """`from_json_values` rebuilds the info from the output of `to_json_values`."""
    # --- arrange ----------------------
    separation_info = SuiteSeparationInfo(l1_separations=(1.0, 1.5), formula_scaled_l1_separations=(0.5, 0.75))

    # --- act / assert -----------------
    assert SuiteSeparationInfo.from_json_values(separation_info.to_json_values()) == separation_info
