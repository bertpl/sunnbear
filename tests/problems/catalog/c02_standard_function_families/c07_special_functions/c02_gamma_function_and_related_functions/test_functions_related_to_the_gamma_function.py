"""The formulas of the functions related to the gamma function keep their precision next to their root, and are finite
at their poles.

`test_formulas.py` and `test_stirlings_approximation.py` hold the other tests of the category's formulas.
"""

import math

import numpy as np
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c07_special_functions import (
    c02_gamma_function_and_related_functions as gamma_category,
)
from sunnbear._core.problems.core import CandidateTestProblem, FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE, LOWEST_ABS_VALUE_AWAY_FROM_ROOTS
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

from .mpmath_comparison_specs import barnes_g_function_in_mpmath, reciprocal_gamma_function_in_mpmath

_EXTREMUM_LOCATIONS = gamma_category.extremum_locations_and_pole_offset.EXTREMUM_LOCATIONS
_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 1)
_DIGAMMA_FUNCTION_NUMBER = (2, 7, 2, 3)
_LOG_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 4)
_BARNES_G_FUNCTION_NUMBER = (2, 7, 2, 5)
_RECIPROCAL_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 6)
_HADAMARDS_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 7)
_POLYGAMMA_FUNCTION_NUMBER = (2, 7, 2, 8)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


# ==================================================================================================
#  Next to a root
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
@pytest.mark.parametrize(
    "formula_number, root_of, share_of_width",
    [
        pytest.param(
            _GAMMA_FUNCTION_NUMBER,
            lambda n, d, _width: _EXTREMUM_LOCATIONS[int(n)] + d,
            2.0**_LOG2_DISTANCE_FROM_ROOT,
            id="gamma_function",
        ),
        pytest.param(
            _LOG_GAMMA_FUNCTION_NUMBER,
            lambda n, _m, d, _width: _EXTREMUM_LOCATIONS[int(n)] + d,
            2.0**_LOG2_DISTANCE_FROM_ROOT,
            id="log_gamma_function",
        ),
        pytest.param(
            _HADAMARDS_GAMMA_FUNCTION_NUMBER,
            lambda r, _a, _b: r,
            2.0**_LOG2_DISTANCE_FROM_ROOT,
            id="hadamards_gamma_function",
        ),
        # a root of the polygamma function can lie so close to a pole that a share of the width would reach beyond it
        pytest.param(_POLYGAMMA_FUNCTION_NUMBER, lambda _n, _m, r, _d, _b: r, 0.0, id="polygamma_function"),
    ],
)
def test_formula_changes_sign_next_to_its_root(formula_number, root_of, share_of_width, c):
    """At `share_of_width` of the interval's width, and at least 2 ulps, on both sides of its root ``r + c``, every
    candidate is nonzero, with opposite signs.

    Next to a root close to an extremum, or on a flat tail, a plain difference of 2 float64 values would be rounding
    noise there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = root_of(*candidate.id.param_values) + c
        distance = max((candidate.b - candidate.a) * share_of_width, 2.0 * math.ulp(root))
        value_left, value_right = candidate.xc_fun(root - distance, c), candidate.xc_fun(root + distance, c)
        assert min(value_left, value_right) < 0.0 < max(value_left, value_right), candidate.id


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
@pytest.mark.parametrize(
    "formula_number",
    [_DIGAMMA_FUNCTION_NUMBER, _LOG_GAMMA_FUNCTION_NUMBER],
    ids=["digamma_function", "log_gamma_function"],
)
def test_formula_is_finite_at_its_poles(formula_number):
    """At and next to every pole in its interval, every candidate is finite, and at most 2^121 in magnitude.

    The bound is 2^121, because a float64 lies at least about 2^-120 from each moved pole, and ``|psi|`` is about 1
    divided by that distance there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    offsets = [0.0, *(side * offset for side in (-1.0, 1.0) for offset in (5e-324, 2.0**-60, 2.0**-52, 2.0**-40))]

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        for pole in range(math.ceil(candidate.a), min(math.floor(candidate.b), 0) + 1):
            for c in (0.0, 2.0**-60, -(2.0**-60), 0.1, -0.1):
                for offset in offsets:
                    value = candidate.xc_fun(pole + c + offset, c)
                    assert abs(value) <= 2.0**121, (candidate.id, pole, c, offset)


def test_polygamma_function_is_finite_at_its_poles():
    """The polygamma function is finite at and next to the poles in its interval, also where ``c`` moves them."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_POLYGAMMA_FUNCTION_NUMBER)
    offsets = [0.0, *(side * offset for side in (-1.0, 1.0) for offset in (5e-324, 2.0**-60, 2.0**-52, 2.0**-40))]

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        _, m, r, _, b = candidate.id.param_values
        if m > 0.0 and b > 0.0:
            for pole in (1.0 - m, 0.0):
                for c in (0.0, 2.0**-60, -(2.0**-60), 0.1, -0.1):
                    moved_pole = -m + (pole + m) * (r + m + c) / (r + m)
                    for offset in offsets:
                        assert math.isfinite(candidate.xc_fun(moved_pole + offset, c)), (candidate.id, pole, c, offset)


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
    "formula_number",
    [_BARNES_G_FUNCTION_NUMBER, _RECIPROCAL_GAMMA_FUNCTION_NUMBER, _HADAMARDS_GAMMA_FUNCTION_NUMBER],
    ids=["barnes_g_function", "reciprocal_gamma_function", "hadamards_gamma_function"],
)
def test_values_neither_exceed_the_limit_nor_underflow(formula_number):
    """At each recipe's first, middle and last tuple, for every ``c`` of the c-range, ``|f|`` is at most
    `HIGHEST_ABS_FUNCTION_VALUE` on the interval, and at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS` at its bounds."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        highest_abs_value, lowest_abs_value_at_bounds = _extreme_abs_values_over_the_c_range(candidate)
        assert highest_abs_value <= HIGHEST_ABS_FUNCTION_VALUE, candidate.id
        assert lowest_abs_value_at_bounds >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS, candidate.id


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
