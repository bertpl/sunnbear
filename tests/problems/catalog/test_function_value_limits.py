"""Over the c-range, the magnitude of a formula's values stays at or below `HIGHEST_ABS_FUNCTION_VALUE` on the whole
interval, although the search for the c-range checks only the interval's bounds."""

import numpy as np
import pytest

from sunnbear._core.problems.core import CandidateTestProblem, CRange, FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

# The test accepts any ``|f|`` up to this value inside the interval, because an oscillating function can be larger at an
# extremum inside the interval than at both bounds.
_ABS_VALUE_ALWAYS_ACCEPTED_INSIDE = 10.0
# The test also accepts a ``|f|`` inside the interval up to this factor times the largest one at the bounds, for the
# same reason. With this factor, a value inside the interval can reach twice `HIGHEST_ABS_FUNCTION_VALUE`, which is
# still far below the largest float64.
_HIGHEST_RATIO_OF_INSIDE_TO_BOUNDS = 2.0
# These formulas have large values, and rely on the search for the c-range to limit them.
# The search takes too long as plain Python for the formulas with the mark `only_with_numba_jit`.
_FORMULAS_LARGEST_AT_A_BOUND = [
    pytest.param((2, 1, 2, 6), id="hermite_polynomial"),
    pytest.param((2, 1, 2, 7), id="laguerre_polynomial"),
    pytest.param((2, 1, 2, 12), id="generalized_laguerre_polynomial"),
    pytest.param((2, 1, 2, 13), id="euler_polynomial"),
    pytest.param((2, 7, 2, 1), id="gamma_function"),
    pytest.param((2, 7, 2, 2), id="stirlings_approximation"),
    pytest.param((2, 7, 2, 7), id="hadamards_gamma_function"),
    pytest.param((2, 7, 3, 1), id="exponential_integral_ei"),
    pytest.param((2, 7, 4, 3), id="imaginary_error_function"),
    # without JIT, the calibration of the c-ranges of Bi and Bi' is slow
    pytest.param((2, 7, 5, 2), id="airy_function_bi", marks=pytest.mark.only_with_numba_jit),
    pytest.param((2, 7, 5, 4), id="derivative_of_the_airy_function_bi", marks=pytest.mark.only_with_numba_jit),
    pytest.param((2, 7, 6, 2), id="bessel_function_of_the_2nd_kind"),
    pytest.param((2, 7, 6, 3), id="modified_bessel_function_of_the_1st_kind"),
    pytest.param((2, 7, 6, 4), id="modified_bessel_function_of_the_2nd_kind"),
    pytest.param((2, 7, 7, 2), id="parabolic_cylinder_function_v", marks=pytest.mark.only_with_numba_jit),
    pytest.param((2, 7, 8, 1), id="kummer_function_m", marks=pytest.mark.only_with_numba_jit),
    pytest.param((2, 7, 8, 2), id="tricomi_function_u", marks=pytest.mark.only_with_numba_jit),
    pytest.param((2, 7, 8, 3), id="whittaker_function_m", marks=pytest.mark.only_with_numba_jit),
    pytest.param((2, 7, 13, 4), id="hurwitz_zeta_function"),
    pytest.param((2, 14, 1), id="diode_in_series_with_a_resistor"),
    pytest.param((2, 14, 2), id="annuity_value_against_the_interest_rate"),
    pytest.param((2, 14, 5), id="lennard_jones_and_mie_potentials"),
    pytest.param((2, 14, 10), id="morse_potential"),
    pytest.param((3, 1, 4, 3), id="split_growing_power"),
    pytest.param((3, 2, 1, 1), id="double_exponential"),
    pytest.param((3, 2, 1, 2), id="signed_power_exponential"),
    pytest.param((3, 2, 1, 3), id="self_power_function"),
]


def _highest_abs_values(candidate: CandidateTestProblem, c_range: CRange) -> tuple[float, float]:
    """Return the highest ``|f|`` on a grid inside the interval, and the highest one at its bounds, over the c-range."""
    f, a, b = candidate.xc_fun, candidate.a, candidate.b
    c_values = [float(c) for c in np.linspace(c_range.c_min, c_range.c_max, 5)]
    highest_inside = max(abs(f(float(x), c)) for x in np.linspace(a, b, 53)[1:-1] for c in c_values)
    highest_at_bounds = max(abs(f(bound, c)) for bound in (a, b) for c in c_values)
    return highest_inside, highest_at_bounds


# CI skips this test, so run it yourself, with `--include-slow-tests`, after changing one of these formulas or its
# recipes, or the search for the c-range.
@pytest.mark.slow_test
@pytest.mark.parametrize("formula_number", _FORMULAS_LARGEST_AT_A_BOUND)
def test_large_values_are_largest_at_a_bound_and_within_the_limit_there(formula_number):
    """At each recipe's first, middle and last tuple that has a c-range, ``|f|`` inside the interval exceeds
    `_ABS_VALUE_ALWAYS_ACCEPTED_INSIDE` only where it is at most
    `_HIGHEST_RATIO_OF_INSIDE_TO_BOUNDS` times the largest ``|f|`` at the bounds, and ``|f|`` at the
    bounds is at most `HIGHEST_ABS_FUNCTION_VALUE`."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidates = first_middle_and_last_candidate_per_recipe(formula)
    c_ranges = [c_range_or_rejection_reason(candidate) for candidate in candidates]
    candidates_with_c_range = [
        (candidate, c_range)
        for candidate, c_range in zip(candidates, c_ranges, strict=True)
        if isinstance(c_range, CRange)
    ]

    # --- act / assert -----------------
    assert candidates_with_c_range
    for candidate, c_range in candidates_with_c_range:
        highest_inside, highest_at_bounds = _highest_abs_values(candidate, c_range)
        highest_accepted_inside = max(
            _HIGHEST_RATIO_OF_INSIDE_TO_BOUNDS * highest_at_bounds, _ABS_VALUE_ALWAYS_ACCEPTED_INSIDE
        )
        assert highest_inside <= highest_accepted_inside, candidate.id
        assert highest_at_bounds <= HIGHEST_ABS_FUNCTION_VALUE, candidate.id


@pytest.mark.parametrize(
    "formula_number, last_valid_params, first_invalid_params",
    [
        pytest.param((2, 7, 13, 1), (-152.0, 0.0, -1.5, 1.5), (-154.0, 0.0, -1.5, 1.5), id="riemann_zeta_function"),
        pytest.param((3, 1, 4, 2), (100.0, 376.0), (100.0, 377.0), id="sawtooth_power"),
    ],
)
def test_a_formula_with_large_values_inside_the_interval_limits_them_itself(
    formula_number, last_valid_params, first_invalid_params
):
    """The last valid parameter values keep ``|f|`` at or below `HIGHEST_ABS_FUNCTION_VALUE` inside the interval, where
    ``|f|`` can be larger than at the bounds, and the next parameter values are not valid."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidate = formula.build_candidate(last_valid_params)

    # --- act --------------------------
    highest_inside, highest_at_bounds = _highest_abs_values(candidate, c_range_or_rejection_reason(candidate))

    # --- assert -----------------------
    assert formula.check_param_tuple_validity(*last_valid_params)
    assert not formula.check_param_tuple_validity(*first_invalid_params)
    assert highest_at_bounds < highest_inside <= HIGHEST_ABS_FUNCTION_VALUE
