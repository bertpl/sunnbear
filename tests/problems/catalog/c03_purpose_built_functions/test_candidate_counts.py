"""Every formula of category 3 gives its expected number of candidates, each changing sign in its interval."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry

# Each entry holds a formula's number and its candidate count. The count adds up the tuples of all its recipes, and
# subtracts the tuples that 2 recipes share, because those would otherwise count twice.
CANDIDATE_COUNTS = [
    pytest.param((3, 1, 1, 1), 201, id="split_slope_linear"),
    pytest.param((3, 1, 1, 2), 110 + 95 + 8 * 10 + 8 * 10, id="split_power_linear"),
    pytest.param((3, 1, 1, 3), 200 + 50 + 80, id="split_power_serpentine"),
    pytest.param((3, 1, 1, 4), 201, id="x_dependent_split_power_linear"),
    pytest.param((3, 1, 2, 1), 7 * 33, id="split_slope_sine"),
    pytest.param((3, 1, 2, 2), 4 * 48 + 4 * 4 * 4, id="split_power_sine"),
    # the subtracted 2 are the tuples at s = 0.1 that the recipes of few roots and of a nearly plain sine share
    pytest.param((3, 1, 2, 3), 250 + 100 + 50 - 2, id="x_dependent_signed_power_sine"),
    pytest.param((3, 1, 2, 4), 400 + 100, id="x_dependent_split_power_sine"),
    # each recipe's subset holds its grid's corners; of the 8 tuples subtracted, 4 are invalid: p = 1, at k = 1 and at
    # k = 512, in each of the 2 recipes close to p = 1; the other 4 are duplicates that 2 recipes both hold: p = 1/2 and
    # p = 2, each at k = 1 and at k = 512
    pytest.param((3, 1, 2, 5), 4 * 100 - 4 - 4, id="signed_power_topologists_sine"),
    pytest.param((3, 1, 3, 1), 111 + 100 + 111 + 200 - 4, id="line_with_discontinuous_root"),
    pytest.param((3, 1, 3, 2), 81 + 300, id="self_root_function"),
    pytest.param((3, 1, 4, 1), 100 + 70 - 3, id="signed_power_tanh"),
    pytest.param((3, 1, 4, 2), 100 + 50 - 2, id="sawtooth_power"),
    # the subtracted 18 are the extra copies of the tuples that several recipes share: 2 recipes add more tuples inside
    # the w ranges of the slowly growing and of the fast-growing power, and those 2 ranges meet at w = 10^-2
    pytest.param((3, 1, 4, 3), 150 + 300 + 150 + 50 + 100 - 18, id="split_growing_power"),
    pytest.param((3, 2, 1, 1), 111 + 101 + 101 + 100 + 160 + 24 + 24 - 4, id="double_exponential"),
    # the subtracted 4 and 6 are the tuples with the invalid p = 1 in 2 recipes
    pytest.param((3, 2, 1, 2), 120 + 80 + (200 - 4) + 80 + (200 - 6) - 3, id="signed_power_exponential"),
    pytest.param((3, 2, 1, 3), 120 + 80 + 150 + 100 - 1, id="self_power_function"),
    # the subtracted 2 are the values s = 10^-8 and s = 1, which 2 recipes share
    pytest.param((3, 2, 1, 4), 101 + 81 + 201 - 2, id="line_times_exponential"),
    pytest.param((3, 2, 2, 1), 160 + 100 - 3, id="log_uniform_noise_steps"),
    pytest.param((3, 2, 2, 2), 121 + 101 + 200, id="line_with_noise"),
    pytest.param((3, 2, 2, 3), 400, id="log_scale_smooth_noise_additive"),
    # the subtracted 2 are the corners at w = 10^-2, which the subsets of both recipes hold
    pytest.param((3, 2, 2, 4), 120 + 300 - 2, id="log_scale_smooth_noise_multiplicative"),
    # the subtracted 2 are the corners at w = 1, which the subsets of both recipes hold
    pytest.param((3, 2, 2, 5), 300 + 60 - 2, id="log_scale_smooth_noise_power"),
    pytest.param((3, 2, 3, 1), 120 + 120 + 200 - 16, id="line_with_curved_ends"),
    pytest.param((3, 2, 4, 1), 160 + 120 + 150 - 4, id="line_with_ripples"),
    pytest.param((3, 2, 5, 1), 300, id="tanh_topologists_sine"),
    # the subtracted 2 are the tuples with the invalid p = 1
    pytest.param((3, 2, 6, 1), 250 - 2, id="generalized_topologists_sine"),
    # each recipe's subset holds its grid's corners, so 2 neighboring recipes share the 2 tuples at the value of s where
    # their ranges meet, at n = 1 and at n = 1024
    pytest.param((3, 2, 7, 1), 100 + 100 + 300 - 2 - 2, id="line_times_stepped_exponential"),
    pytest.param((3, 3, 1, 1), 1 + 130 + 143 + 44 - 2, id="recursive_wobble_1"),
    # the subtracted 1 is the tuple n = 40, q = 3, p = 2^4, at which the values of f span more than
    # HIGHEST_N_DECADES_OF_FUNCTION_VALUES decades
    pytest.param((3, 3, 1, 2), 28 + 213 + 125 - 1, id="recursive_wobble_2"),
    pytest.param((3, 3, 1, 3), 120 + 100 - 11, id="log_periodic_swings"),
]


def test_the_parametrization_names_every_formula_of_category_3():
    """`CANDIDATE_COUNTS` names exactly the formulas of category 3."""
    # --- act --------------------------
    formula_numbers_in_category = {formula.number for formula in FormulaRegistry.formulas() if formula.number[0] == 3}

    # --- assert -----------------------
    assert {param.values[0] for param in CANDIDATE_COUNTS} == formula_numbers_in_category


@pytest.mark.parametrize("formula_number, n_candidates", CANDIDATE_COUNTS)
def test_every_formula_gives_its_number_of_candidates_with_opposite_signs_at_the_bounds(formula_number, n_candidates):
    """A formula gives its expected number of candidates, and at ``c = 0`` each candidate is negative at one bound of
    its interval and positive at the other."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act --------------------------
    candidates = formula.build_all_candidates()

    # --- assert -----------------------
    assert len(candidates) == n_candidates
    for candidate in candidates:
        value_at_a, value_at_b = candidate.xc_fun(candidate.a, 0.0), candidate.xc_fun(candidate.b, 0.0)
        assert min(value_at_a, value_at_b) < 0.0 < max(value_at_a, value_at_b), candidate.id
