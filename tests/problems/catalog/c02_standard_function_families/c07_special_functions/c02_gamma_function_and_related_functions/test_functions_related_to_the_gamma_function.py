"""The formulas of the functions related to the gamma function agree with mpmath, keep their precision next to their
root, and are finite at their poles.

`test_formulas.py` and `test_stirlings_approximation.py` hold the other tests of the category's formulas.
"""

import math

import mpmath
import numpy as np
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c07_special_functions import (
    c02_gamma_function_and_related_functions as gamma_category,
)
from sunnbear._core.problems.core import CandidateTestProblem, FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE, HIGHEST_N_DECADES_OF_FUNCTION_VALUES
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position
from tests.utils.double_double.helpers import to_mpmath
from tests.utils.math_functions.special_functions.gamma.mpmath_hadamards_gamma_function import (
    mpmath_hadamards_gamma_function,
)
from tests.utils.math_functions.special_functions.gamma.mpmath_polygamma_function import mpmath_polygamma_function

_EXTREMUM_LOCATIONS = gamma_category.extremum_locations_and_pole_offset.EXTREMUM_LOCATIONS
_POLE_OFFSET = to_mpmath(gamma_category.extremum_locations_and_pole_offset.POLE_OFFSET)
_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 1)
_DIGAMMA_FUNCTION_NUMBER = (2, 7, 2, 3)
_LOG_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 4)
_BARNES_G_FUNCTION_NUMBER = (2, 7, 2, 5)
_RECIPROCAL_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 6)
_HADAMARDS_GAMMA_FUNCTION_NUMBER = (2, 7, 2, 7)
_POLYGAMMA_FUNCTION_NUMBER = (2, 7, 2, 8)
# Some solvers square the function's values, so ``|f|`` must be at least this value at the interval's bounds.
_LOWEST_ABS_VALUE_AT_BOUNDS = 10.0 ** (-0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


# ==================================================================================================
#  Agreement with mpmath
# ==================================================================================================
def _digamma_function_reference(x: float, c: float, *_: float) -> mpmath.mpf:
    """Return ``psi(x - c)``, with ``x - c`` rounded to a float64 and the poles moved right, as in the formula."""
    return mpmath.digamma(mpmath.mpf(x - c) - _POLE_OFFSET)


def _log_gamma_function_reference(x: float, c: float, n: float, _m: float, d: float, _width: float) -> mpmath.mpf:
    """Return ``ln|Gamma(y)| - ln|Gamma(r)|``, with ``y`` stretched about the poles at ``-n`` and ``1 - n``."""
    r = _EXTREMUM_LOCATIONS[int(n)] + d
    if n == 0.0:
        upper_end = math.inf
    else:
        upper_end = 1.0
    y = mpmath_shifted_or_stretched_position(x + n, c, r + n, upper_end) - n
    return mpmath.re(mpmath.loggamma(y - _POLE_OFFSET)) - mpmath.re(mpmath.loggamma(r - _POLE_OFFSET))


def _barnes_g_function_reference(x: float, c: float, *_: float) -> mpmath.mpf:
    """Return ``G(x - c)``."""
    return mpmath.barnesg(mpmath.mpf(x) - c)


def _reciprocal_gamma_function_reference(x: float, c: float, d: float, *_: float) -> mpmath.mpf:
    """Return ``1/Gamma(x - c) - d``."""
    return mpmath.rgamma(mpmath.mpf(x) - c) - d


def _hadamards_gamma_function_reference(x: float, c: float, r: float, _a: float, b: float) -> mpmath.mpf:
    """Return ``H(y) - H(r)``, with ``y`` stretched about ``b`` for ``c < 0``."""
    x, c, r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(r)
    if c < 0:
        y = b - (b - x) * (b - r) / (b - r - c)
    else:
        y = x - c
    return mpmath_hadamards_gamma_function(y) - mpmath_hadamards_gamma_function(r)


def _polygamma_function_reference(x: float, c: float, n: float, m: float, r: float, _d: float, _b: float) -> mpmath.mpf:
    """Return ``psi^(n)(y) - psi^(n)(r)``, with ``y`` stretched about the pole at ``-m``, or at 0 for ``c, r < 0``."""
    x, c, r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(r)
    pole = 0 if c < 0 and r < 0 else -int(m)
    y = pole + (x - pole) * (r - pole) / (r + c - pole)
    order = int(n)
    return mpmath_polygamma_function(order, y - _POLE_OFFSET) - mpmath_polygamma_function(order, r - _POLE_OFFSET)


@pytest.mark.parametrize("c", [0.0, 2.0**-22, -(2.0**-22)])
@pytest.mark.parametrize(
    "formula_number, reference",
    [
        pytest.param(_DIGAMMA_FUNCTION_NUMBER, _digamma_function_reference, id="digamma_function"),
        pytest.param(_LOG_GAMMA_FUNCTION_NUMBER, _log_gamma_function_reference, id="log_gamma_function"),
        pytest.param(_BARNES_G_FUNCTION_NUMBER, _barnes_g_function_reference, id="barnes_g_function"),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER, _reciprocal_gamma_function_reference, id="reciprocal_gamma_function"
        ),
        pytest.param(
            _HADAMARDS_GAMMA_FUNCTION_NUMBER, _hadamards_gamma_function_reference, id="hadamards_gamma_function"
        ),
        pytest.param(_POLYGAMMA_FUNCTION_NUMBER, _polygamma_function_reference, id="polygamma_function"),
    ],
)
def test_formula_agrees_with_mpmath(formula_number, reference, c):
    """At each recipe's first, middle and last tuple, the formula is within 1e-11 of mpmath, relatively, across the
    interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        for share in (0.0, 1e-9, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0):
            x = a + share * (b - a)
            with mpmath.workdps(80):
                expected = float(reference(x, c, *candidate.id.param_values))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-11, abs=0.0), (candidate.id, x)


# ==================================================================================================
#  Next to a root
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
@pytest.mark.parametrize(
    "formula_number, root_of",
    [
        pytest.param(_GAMMA_FUNCTION_NUMBER, lambda n, d, _width: _EXTREMUM_LOCATIONS[int(n)] + d, id="gamma_function"),
        pytest.param(
            _LOG_GAMMA_FUNCTION_NUMBER,
            lambda n, _m, d, _width: _EXTREMUM_LOCATIONS[int(n)] + d,
            id="log_gamma_function",
        ),
        pytest.param(_HADAMARDS_GAMMA_FUNCTION_NUMBER, lambda r, _a, _b: r, id="hadamards_gamma_function"),
    ],
)
def test_formula_changes_sign_next_to_its_root(formula_number, root_of, c):
    """At ``2^-44`` of the interval's width on both sides of its root ``r + c``, every candidate is nonzero, with
    opposite signs.

    Next to a root close to an extremum, or on a flat tail, a plain difference of 2 float64 values would be rounding
    noise there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = root_of(*candidate.id.param_values) + c
        distance = max((candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT, 2.0 * math.ulp(root))
        value_left, value_right = candidate.xc_fun(root - distance, c), candidate.xc_fun(root + distance, c)
        assert min(value_left, value_right) < 0.0 < max(value_left, value_right), candidate.id


@pytest.mark.parametrize("c", [0.0, 0.1, -0.1])
@pytest.mark.parametrize(
    "formula_number, param_values, reference",
    [
        pytest.param(
            _BARNES_G_FUNCTION_NUMBER, (14.0, 0.5, 16.0), _barnes_g_function_reference, id="barnes_g_function"
        ),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER,
            (0.0, -30.5, 2.0),
            _reciprocal_gamma_function_reference,
            id="reciprocal_gamma_function",
        ),
    ],
)
def test_formula_keeps_its_relative_precision_next_to_its_zeros(formula_number, param_values, reference, c):
    """At the floats next to ``c - k``, the zeros of ``G`` and of ``1/Gamma`` shifted by ``c``, each formula is within
    1e-14 of mpmath, relatively."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate(param_values)

    # --- act / assert -----------------
    for k in range(math.ceil(-candidate.a)):
        for x in (math.nextafter(c - k, -math.inf), c - k, math.nextafter(c - k, math.inf)):
            with mpmath.workdps(80):
                expected = float(reference(x, c, *candidate.id.param_values))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-14, abs=0.0), x


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
def test_polygamma_function_changes_sign_next_to_its_root(c):
    """Every candidate of the polygamma function has opposite signs 2 ulps below and 2 ulps above its root ``r + c``.

    The roots can lie so close to a pole that the distance of `test_formula_changes_sign_next_to_its_root` would reach
    beyond it.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_POLYGAMMA_FUNCTION_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = candidate.id.param_values[2] + c
        distance = 2.0 * math.ulp(root)
        value_left, value_right = candidate.xc_fun(root - distance, c), candidate.xc_fun(root + distance, c)
        assert min(value_left, value_right) < 0.0 < max(value_left, value_right), candidate.id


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
    """At and next to the first and the last pole in its interval, also where ``c`` moves the pole, the polygamma
    function is finite, for the first, middle and last tuple of each recipe whose interval holds poles."""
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
def test_squares_of_the_values_neither_overflow_nor_underflow(formula_number):
    """At each recipe's first, middle and last tuple, for every ``c`` of the c-range, ``|f|`` is at most
    `HIGHEST_ABS_FUNCTION_VALUE` on the interval, and at least `_LOWEST_ABS_VALUE_AT_BOUNDS` at its bounds."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        highest_abs_value, lowest_abs_value_at_bounds = _extreme_abs_values_over_the_c_range(candidate)
        assert highest_abs_value <= HIGHEST_ABS_FUNCTION_VALUE, candidate.id
        assert lowest_abs_value_at_bounds >= _LOWEST_ABS_VALUE_AT_BOUNDS, candidate.id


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
            (0.0, -0.5, 96.0),
            id="reciprocal_gamma_function_with_valid_value_on_tail",
        ),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER,
            (0.0, -0.5, 97.0),
            id="reciprocal_gamma_function_with_too_low_value_on_tail",
        ),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER, (1e-140, 1.0, 1e3), id="reciprocal_gamma_function_with_valid_level"
        ),
        pytest.param(
            _RECIPROCAL_GAMMA_FUNCTION_NUMBER, (1e-160, 1.0, 1e3), id="reciprocal_gamma_function_with_too_low_level"
        ),
        pytest.param(
            _HADAMARDS_GAMMA_FUNCTION_NUMBER, (-94.0, -200.0, 1.0), id="hadamards_gamma_function_with_valid_level"
        ),
        pytest.param(
            _HADAMARDS_GAMMA_FUNCTION_NUMBER, (-95.0, -200.0, 1.0), id="hadamards_gamma_function_with_too_low_level"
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
    is_valid = formula.is_param_tuple_valid(*param_values)
    highest_abs_value, lowest_abs_value_at_bounds = _extreme_abs_values_over_the_c_range(
        formula.build_candidate(param_values)
    )

    # --- assert -----------------------
    assert is_valid == (
        highest_abs_value <= HIGHEST_ABS_FUNCTION_VALUE and lowest_abs_value_at_bounds >= _LOWEST_ABS_VALUE_AT_BOUNDS
    )
