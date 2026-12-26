"""The formulas of the functions related to the gamma function agree with mpmath, keep their precision next to their
root, and are finite at their poles.

`test_formulas.py` and `test_stirlings_approximation.py` test the category's 2 other formulas.
"""

import math

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c07_special_functions import (
    c02_gamma_function_and_related_functions as gamma_category,
)
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position
from tests.utils.math_functions.special_functions.gamma.mpmath_references import (
    mpmath_hadamard_gamma_function,
    mpmath_log_abs_gamma,
)

_EXTREMUM_LOCATIONS = gamma_category.gamma_function_extrema_and_poles.EXTREMUM_LOCATIONS
_DIGAMMA_NUMBER = (2, 7, 2, 3)
_LOG_GAMMA_NUMBER = (2, 7, 2, 4)
_BARNES_G_NUMBER = (2, 7, 2, 5)
_RECIPROCAL_GAMMA_NUMBER = (2, 7, 2, 6)
_HADAMARDS_GAMMA_NUMBER = (2, 7, 2, 7)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


# ==================================================================================================
#  Agreement with mpmath
# ==================================================================================================
def _pole_offset() -> mpmath.mpf:
    """Return the distance by which the formulas with poles move them right."""
    return mpmath.mpf(2) ** -60 + mpmath.mpf(2) ** -120


def _digamma_reference(x: float, c: float, *_: float) -> mpmath.mpf:
    """Return ``psi(x - c)``, with ``x - c`` rounded to a float64 and the poles moved right, as in the formula."""
    return mpmath.digamma(mpmath.mpf(x - c) - _pole_offset())


def _log_gamma_reference(x: float, c: float, n: float, _m: float, d: float, _width: float) -> mpmath.mpf:
    """Return ``ln|Gamma(y)| - ln|Gamma(r)|``, with ``y`` stretched about the poles at ``-n`` and ``1 - n``."""
    r = _EXTREMUM_LOCATIONS[int(n)] + d
    if n == 0.0:
        distance_between_poles = math.inf
    else:
        distance_between_poles = 1.0
    y = mpmath_shifted_or_stretched_position(x + n, c, r + n, distance_between_poles) - n
    return mpmath_log_abs_gamma(y - _pole_offset()) - mpmath_log_abs_gamma(r - _pole_offset())


def _barnes_g_reference(x: float, c: float, *_: float) -> mpmath.mpf:
    """Return ``G(x - c)``."""
    return mpmath.barnesg(mpmath.mpf(x) - c)


def _reciprocal_gamma_reference(x: float, c: float, d: float, *_: float) -> mpmath.mpf:
    """Return ``1/Gamma(x - c) - d``."""
    return mpmath.rgamma(mpmath.mpf(x) - c) - d


def _hadamards_gamma_reference(x: float, c: float, r: float, _a: float, b: float) -> mpmath.mpf:
    """Return ``H(y) - H(r)``, with ``y`` stretched about ``b`` for ``c < 0``."""
    x, c, r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(r)
    if c < 0:
        y = b - (b - x) * (b - r) / (b - r - c)
    else:
        y = x - c
    return mpmath_hadamard_gamma_function(y) - mpmath_hadamard_gamma_function(r)


@pytest.mark.parametrize("c", [0.0, 2.0**-22, -(2.0**-22)])
@pytest.mark.parametrize(
    "formula_number, reference",
    [
        pytest.param(_DIGAMMA_NUMBER, _digamma_reference, id="digamma"),
        pytest.param(_LOG_GAMMA_NUMBER, _log_gamma_reference, id="log_gamma"),
        pytest.param(_BARNES_G_NUMBER, _barnes_g_reference, id="barnes_g"),
        pytest.param(_RECIPROCAL_GAMMA_NUMBER, _reciprocal_gamma_reference, id="reciprocal_gamma"),
        pytest.param(_HADAMARDS_GAMMA_NUMBER, _hadamards_gamma_reference, id="hadamards_gamma"),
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
def _root_of_log_gamma(n: float, _m: float, d: float, _width: float) -> float:
    """Return the root of the log-gamma formula at ``c = 0``."""
    return _EXTREMUM_LOCATIONS[int(n)] + d


def _root_of_hadamards_gamma(r: float, _a: float, _b: float) -> float:
    """Return the root of the formula of Hadamard's gamma function at ``c = 0``."""
    return r


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
@pytest.mark.parametrize(
    "formula_number, root_of",
    [
        pytest.param(_LOG_GAMMA_NUMBER, _root_of_log_gamma, id="log_gamma"),
        pytest.param(_HADAMARDS_GAMMA_NUMBER, _root_of_hadamards_gamma, id="hadamards_gamma"),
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


@pytest.mark.parametrize("formula_number", [_BARNES_G_NUMBER, _RECIPROCAL_GAMMA_NUMBER], ids=["barnes_g", "1/gamma"])
@pytest.mark.parametrize("c", [0.0, 0.1, -0.1])
def test_formula_keeps_its_relative_precision_next_to_its_zeros(formula_number, c):
    """At the floats next to ``c - k``, the zeros of ``G`` and of ``1/Gamma`` shifted by ``c``, each formula is within
    1e-14 of mpmath, relatively."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    if formula_number == _BARNES_G_NUMBER:
        candidate, reference = formula.build_candidate((14.0, 0.5, 16.0)), _barnes_g_reference
    else:
        candidate, reference = formula.build_candidate((0.0, -30.5, 2.0)), _reciprocal_gamma_reference

    # --- act / assert -----------------
    for k in range(math.ceil(-candidate.a)):
        for x in (math.nextafter(c - k, -math.inf), c - k, math.nextafter(c - k, math.inf)):
            with mpmath.workdps(80):
                expected = float(reference(x, c, *candidate.id.param_values))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-14, abs=0.0), x


# ==================================================================================================
#  Size of the values
# ==================================================================================================
@pytest.mark.parametrize("formula_number", [_DIGAMMA_NUMBER, _LOG_GAMMA_NUMBER], ids=["digamma", "log_gamma"])
def test_formula_is_finite_at_its_poles(formula_number):
    """At and next to every pole in its interval, every candidate is finite, and at most 2^121 in magnitude."""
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


def test_values_stay_small_enough_to_be_squared():
    """The highest wave and the lowest tail of ``1/Gamma``, and the highest value and the lowest level of Hadamard's
    gamma function, stay within half of `HIGHEST_N_DECADES_OF_FUNCTION_VALUES` decades of 1.

    In the formula of ``1/Gamma``, ``c`` moves ``x - c`` out of the interval by at most 1. In that of Hadamard's gamma
    function, ``c`` never moves ``y`` above the upper bound.
    """
    # --- arrange ----------------------
    half_of_decades = 0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES
    reciprocal_gamma, hadamards_gamma = gamma_category.f06_reciprocal_gamma, gamma_category.f07_hadamards_gamma
    lowest_x = reciprocal_gamma._LOWEST_LOWER_BOUND - 1.0
    highest_x = reciprocal_gamma._HIGHEST_UPPER_BOUND_AT_LEVEL_0 + 1.0

    # --- act --------------------------
    # right of `lowest_x`, |1/Gamma(x)| = |sin(pi*x)|*Gamma(1 - x)/pi is at most Gamma(1 - lowest_x)/pi
    values = [
        mpmath.gamma(1.0 - lowest_x) / mpmath.pi,
        mpmath.rgamma(highest_x),
        mpmath_hadamard_gamma_function(mpmath.mpf(hadamards_gamma._HIGHEST_UPPER_BOUND)),
        mpmath_hadamard_gamma_function(mpmath.mpf(hadamards_gamma._LOWEST_ROOT) - 0.001),
    ]

    # --- assert -----------------------
    assert all(-half_of_decades <= mpmath.log10(value) <= half_of_decades for value in values)
