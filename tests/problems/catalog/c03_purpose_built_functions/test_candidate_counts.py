"""Every formula of category 3 gives its expected number of candidates, each changing sign in its interval."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry

# Each entry holds a formula's number and its number of candidates: the tuples of its recipes that meet the formula's
# conditions, each counted once.
CANDIDATE_COUNTS = [
    pytest.param((3, 1, 1, 1), 365, id="split_power_linear"),
    pytest.param((3, 1, 1, 2), 330, id="split_power_serpentine"),
    pytest.param((3, 1, 1, 3), 201, id="x_dependent_split_power_linear"),
    pytest.param((3, 1, 2, 1), 231, id="split_slope_sine"),
    pytest.param((3, 1, 2, 2), 252, id="split_power_sine"),
    pytest.param((3, 1, 2, 3), 398, id="x_dependent_signed_power_sine"),
    pytest.param((3, 1, 2, 4), 500, id="x_dependent_split_power_sine"),
    pytest.param((3, 1, 2, 5), 399, id="signed_power_topologists_sine"),
    pytest.param((3, 1, 3, 1), 520, id="line_with_discontinuous_root"),
    pytest.param((3, 1, 3, 2), 381, id="self_root_function"),
    pytest.param((3, 1, 4, 1), 168, id="signed_power_tanh"),
    pytest.param((3, 1, 4, 2), 146, id="sawtooth_power"),
    pytest.param((3, 1, 4, 3), 740, id="split_growing_power"),
    pytest.param((3, 2, 1, 1), 620, id="double_exponential"),
    pytest.param((3, 2, 1, 2), 680, id="signed_power_exponential"),
    pytest.param((3, 2, 1, 3), 450, id="self_power_function"),
    pytest.param((3, 2, 1, 4), 381, id="line_times_exponential"),
    pytest.param((3, 2, 2, 1), 258, id="log_uniform_noise_steps"),
    pytest.param((3, 2, 2, 2), 422, id="line_with_noise"),
    pytest.param((3, 2, 2, 3), 400, id="log_scale_smooth_noise_additive"),
    pytest.param((3, 2, 2, 4), 420, id="log_scale_smooth_noise_multiplicative"),
    pytest.param((3, 2, 2, 5), 359, id="log_scale_smooth_noise_power"),
    pytest.param((3, 2, 3, 1), 440, id="line_with_curved_ends"),
    pytest.param((3, 2, 4, 1), 430, id="line_with_ripples"),
    pytest.param((3, 2, 5, 1), 300, id="tanh_topologists_sine"),
    pytest.param((3, 2, 6, 1), 250, id="generalized_topologists_sine"),
    pytest.param((3, 2, 7, 1), 498, id="line_times_stepped_exponential"),
    pytest.param((3, 3, 1, 1), 315, id="recursive_wobble_1"),
    pytest.param((3, 3, 1, 2), 378, id="recursive_wobble_2"),
    pytest.param((3, 3, 1, 3), 206, id="log_periodic_swings"),
]


def test_the_parametrization_names_every_formula_of_category_3():
    """`CANDIDATE_COUNTS` names exactly the formulas of category 3."""
    # --- act --------------------------
    formula_numbers_in_category = {formula.number for formula in FormulaRegistry.formulas() if formula.number[0] == 3}

    # --- assert -----------------------
    assert {param.values[0] for param in CANDIDATE_COUNTS} == formula_numbers_in_category


@pytest.mark.parametrize("formula_number, n_candidates", CANDIDATE_COUNTS)
def test_every_formula_gives_its_number_of_candidates_with_opposite_signs_at_the_bounds(formula_number, n_candidates):
    """A formula gives its expected number of candidates, and at ``c = 0`` each candidate is negative at one bound
    of its interval and positive at the other."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act --------------------------
    candidates = formula.build_all_candidates()

    # --- assert -----------------------
    assert len(candidates) == n_candidates
    for candidate in candidates:
        value_at_a, value_at_b = candidate.xc_fun(candidate.a, 0.0), candidate.xc_fun(candidate.b, 0.0)
        assert min(value_at_a, value_at_b) < 0.0 < max(value_at_a, value_at_b), candidate.id
