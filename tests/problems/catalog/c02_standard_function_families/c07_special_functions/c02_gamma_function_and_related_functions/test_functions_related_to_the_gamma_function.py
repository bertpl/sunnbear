"""The formulas of the functions related to the gamma function keep their precision next to their zeros, and their
conditions accept exactly the tuples whose values neither exceed `HIGHEST_ABS_FUNCTION_VALUE` nor underflow at the
bounds."""

import math

import numpy as np
import pytest

from sunnbear._core.problems.core import CandidateTestProblem, FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE, LOWEST_ABS_VALUE_AWAY_FROM_ROOTS
from tests.problems.helpers.c_range import c_range_or_rejection_reason

from .mpmath_comparison_specs import barnes_g_function_in_mpmath, reciprocal_gamma_function_in_mpmath

_BARNES_G_FUNCTION_NUMBER = (2, 7, 2, 5)
_RECIPROCAL_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 6)
_HADAMARDS_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 7)


# ==================================================================================================
#  Next to a zero
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 0.1, -0.1])
@pytest.mark.parametrize(
    "formula_number, param_values, mpmath_function",
    [
        pytest.param(_BARNES_G_FUNCTION_NUMBER, (14.0, 0.5, 16.0), barnes_g_function_in_mpmath, id="barnes_g_function"),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER,
            (0.0, -30.5, 2.0),
            reciprocal_gamma_function_in_mpmath,
            id="reciprocal_gamma_function",
        ),
    ],
)
def test_formula_keeps_its_relative_precision_next_to_its_zeros(formula_number, param_values, mpmath_function, c):
    """At the floats next to ``c - k``, the zeros of ``G`` and of ``1/Gamma`` shifted by ``c``, each formula is within
    1e-14 of mpmath, relatively."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate(param_values)

    # --- act / assert -----------------
    for k in range(math.ceil(-candidate.a)):
        for x in (math.nextafter(c - k, -math.inf), c - k, math.nextafter(c - k, math.inf)):
            expected = float(mpmath_function(x, c, *candidate.id.param_values))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-14, abs=0.0), x


# ==================================================================================================
#  Size of the values
# ==================================================================================================
def _extreme_abs_values_over_the_c_range(candidate: CandidateTestProblem) -> tuple[float, float]:
    """Return the highest ``|f|`` on the interval and the lowest ``|f|`` at its bounds, over the calibrated c-range.

    The 2 values come from a dense grid of x and a coarse grid of ``c``, so an extreme between 2 grid values is missed.
    The candidate's parameter values need not be valid for its formula. If the search for the c-range rejects the
    candidate, the 2 values come from ``c = 0`` alone.
    """
    f, a, b = candidate.xc_fun, candidate.a, candidate.b
    c_range = c_range_or_rejection_reason(candidate)
    if isinstance(c_range, str):
        c_values = [0.0]
    else:
        c_values = [float(c) for c in np.linspace(c_range.c_min, c_range.c_max, 5)]
    highest_abs_value = max(abs(f(float(x), c)) for x in np.linspace(a, b, 101) for c in c_values)
    lowest_abs_value_at_bounds = min(abs(f(bound, c)) for bound in (a, b) for c in c_values)
    return highest_abs_value, lowest_abs_value_at_bounds


@pytest.mark.parametrize(
    "formula_number, param_values",
    [
        pytest.param(_BARNES_G_FUNCTION_NUMBER, (18.0, 0.5, 0.5), id="barnes_g_function_below_limit_on_left"),
        pytest.param(_BARNES_G_FUNCTION_NUMBER, (20.0, 0.5, 0.5), id="barnes_g_function_above_limit_on_left"),
        pytest.param(_BARNES_G_FUNCTION_NUMBER, (0.0, 0.5, 20.6), id="barnes_g_function_below_limit_on_right"),
        pytest.param(_BARNES_G_FUNCTION_NUMBER, (0.0, 0.5, 21.7), id="barnes_g_function_above_limit_on_right"),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER, (0.0, -95.2, -94.5), id="reciprocal_gamma_function_below_limit_on_left"
        ),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER, (0.0, -96.5, -95.5), id="reciprocal_gamma_function_above_limit_on_left"
        ),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER,
            (0.0, -0.5, 167.0),
            id="reciprocal_gamma_function_with_valid_value_on_tail",
        ),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER,
            (0.0, -0.5, 170.0),
            id="reciprocal_gamma_function_with_too_low_value_on_tail",
        ),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER, (1e-300, 1.0, 1e3), id="reciprocal_gamma_function_with_valid_level"
        ),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER, (1e-303, 1.0, 1e3), id="reciprocal_gamma_function_with_too_low_level"
        ),
        pytest.param(
            _HADAMARDS_GAMMA_FUNCTION_NUMBER, (-166.0, -200.0, 1.0), id="hadamards_gamma_function_with_valid_level"
        ),
        pytest.param(
            _HADAMARDS_GAMMA_FUNCTION_NUMBER, (-167.0, -200.0, 1.0), id="hadamards_gamma_function_with_too_low_level"
        ),
    ],
)
def test_condition_on_the_size_of_the_values_agrees_with_a_dense_search(formula_number, param_values):
    """On both sides of each limit, a tuple is valid exactly when a dense search finds ``|f|`` within the limits.

    The validity condition evaluates only 2 values of the function, and assumes a wider range of ``c`` than the
    calibrated c-range. It can therefore reject a tuple that the dense search accepts, if that tuple lies closer to a
    limit than the tuples of this test.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act --------------------------
    is_valid = bool(formula.check_param_tuple_validity(*param_values))
    highest_abs_value, lowest_abs_value_at_bounds = _extreme_abs_values_over_the_c_range(
        formula.build_candidate(param_values)
    )

    # --- assert -----------------------
    assert is_valid == (
        highest_abs_value <= HIGHEST_ABS_FUNCTION_VALUE
        and lowest_abs_value_at_bounds >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS
    )
