"""The formulas of the Weierstrass functions agree with mpmath, change sign next to their roots and are finite at their
poles."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.roots_of_candidates import floats_next_to_root
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position
from tests.utils.math_functions.special_functions.mpmath_weierstrass_elliptic_functions import (
    mpmath_weierstrass_p_difference,
    mpmath_weierstrass_sigma,
    mpmath_weierstrass_zeta,
)

_ELLIPTIC_FUNCTION_NUMBER = (2, 7, 12, 1)
_ZETA_FUNCTION_NUMBER = (2, 7, 12, 2)
_SIGMA_FUNCTION_NUMBER = (2, 7, 12, 3)
_MPMATH_DIGITS = 60
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


# ==================================================================================================
#  Agreement with mpmath
# ==================================================================================================
def _argument_moved_off_poles(u: mpmath.mpf) -> mpmath.mpf:
    """Return ``u``, or the nearest even number plus 2^-60 if ``u`` lies closer than 2^-60 to that even number."""
    nearest_pole = 2 * mpmath.nint(u / 2)
    if abs(u - nearest_pole) < 2.0**-60:
        return nearest_pole + 2.0**-60
    else:
        return u


def _elliptic_function_reference(x: float, c: float, q1: float, n: float, d: float, *_: float) -> mpmath.mpf:
    """Return ``p(u) - p(r)``, with ``u`` stretched about the pole at 0 for ``n = 0`` and ``c > 0``."""
    r = mpmath.mpf(d if d > 0.0 else 1.0 + d)
    if n == 0.0:
        u = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
    else:
        u = mpmath.mpf(x) - c
    return mpmath_weierstrass_p_difference(_argument_moved_off_poles(u), r, q1)


def _zeta_function_reference(x: float, c: float, _n1: float, _n2: float, q1: float, *_: float) -> mpmath.mpf:
    """Return ``zeta(x - c)``."""
    return mpmath_weierstrass_zeta(_argument_moved_off_poles(mpmath.mpf(x) - c), q1)


def _sigma_function_reference(x: float, c: float, _n1: float, _n2: float, q1: float, *_: float) -> mpmath.mpf:
    """Return ``sigma(x - c)``."""
    return mpmath_weierstrass_sigma(mpmath.mpf(x) - c, q1)


def _relative_tolerance(formula_number: tuple[int, ...], x: float) -> float:
    """Return 1e-12, or for the sigma function far from 0, the relative accuracy of `weierstrass_sigma`.

    The relative error of `weierstrass_sigma` is at most 5e-12 at ``|x| = 42``, and grows in proportion to ``x^2``, as
    the exponent of ``sigma`` does.
    """
    if formula_number == _SIGMA_FUNCTION_NUMBER:
        return max(1e-12, 5e-12 * (x / 42.0) ** 2)
    else:
        return 1e-12


@pytest.mark.parametrize("c", [0.0, 2.0**-22, -(2.0**-22)])
@pytest.mark.parametrize(
    "formula_number, reference",
    [
        pytest.param(_ELLIPTIC_FUNCTION_NUMBER, _elliptic_function_reference, id="elliptic_function"),
        pytest.param(_ZETA_FUNCTION_NUMBER, _zeta_function_reference, id="zeta_function"),
        pytest.param(_SIGMA_FUNCTION_NUMBER, _sigma_function_reference, id="sigma_function"),
    ],
)
def test_formula_agrees_with_mpmath(formula_number, reference, c):
    """At each recipe's first, middle and last tuple, the formula is within `_relative_tolerance` of mpmath across
    the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        for share in (0.0, 1e-9, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0):
            x = a + share * (b - a)
            with mpmath.workdps(_MPMATH_DIGITS):
                expected = float(reference(x, c, *candidate.id.param_values))
            tolerance = _relative_tolerance(formula_number, x)
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=tolerance, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 2.0**-22, -(2.0**-22)])
def test_elliptic_function_keeps_its_relative_precision_next_to_its_first_root(c):
    """At offsets from 1e-3 down to 1e-12 of the root's distance to the pole, the elliptic function's formula is within
    1e-12 of mpmath, relatively, also for a root close to a lowest point.

    Such a root has a 2nd one close to it. Next to that 2nd root, the allowed error is the effect of a change of x by
    1 float.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_ELLIPTIC_FUNCTION_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        d = candidate.id.param_values[2]
        r = d if d > 0.0 else 1.0 + d
        for relative_offset in (-1e-3, -1e-7, -1e-12, 1e-12, 1e-7, 1e-3):
            x = r * (1.0 + relative_offset) + c
            with mpmath.workdps(_MPMATH_DIGITS):
                expected = float(_elliptic_function_reference(x, c, *candidate.id.param_values))
                value_at_next_float = float(
                    _elliptic_function_reference(math.nextafter(x, math.inf), c, *candidate.id.param_values)
                )
            is_next_to_2nd_root = d < 0.0 and abs(x - c - (1.0 - d)) < 0.1 * abs(x - c - r)
            if is_next_to_2nd_root:
                abs_tolerance = abs(value_at_next_float - expected)
            else:
                abs_tolerance = 0.0
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=abs_tolerance), (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 0.1, -0.1])
def test_sigma_function_keeps_its_relative_precision_next_to_its_roots(c):
    """At the 3 floats nearest to each root ``2*j + c``, the sigma function's formula is within
    `_relative_tolerance` of mpmath."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_SIGMA_FUNCTION_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        n1, n2, *_ = candidate.id.param_values
        for j in range(int(n2), int(n2 + 2.0 * n1) + 1):
            root = 2.0 * j + c
            for x in (math.nextafter(root, -math.inf), root, math.nextafter(root, math.inf)):
                with mpmath.workdps(_MPMATH_DIGITS):
                    if mpmath.mpf(x) - c == 2 * j:
                        expected = 0.0
                    else:
                        expected = float(_sigma_function_reference(x, c, *candidate.id.param_values))
                tolerance = _relative_tolerance(_SIGMA_FUNCTION_NUMBER, x)
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=tolerance, abs=0.0), (candidate.id, x)


# ==================================================================================================
#  Next to a root
# ==================================================================================================
def _elliptic_function_roots(_q1: float, n: float, d: float, _d1: float, _d2: float) -> list[float]:
    """Return the first, the 2 middle and the last root at ``c = 0``: ``2*j - r`` and ``2*j + r`` around pole ``j``."""
    r = d if d > 0.0 else 1.0 + d
    if n == 0.0:
        return [r]
    else:
        middle_pole = 2.0 * math.ceil(0.5 * n)
        return [r, middle_pole - r, middle_pole + r, 2.0 * n + r]


def _sigma_function_roots(n1: float, n2: float, _q1: float, _d1: float, _d2: float) -> list[float]:
    """Return the first, the middle and the last root at ``c = 0``."""
    return [2.0 * n2, 2.0 * (n2 + n1), 2.0 * (n2 + 2.0 * n1)]


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
@pytest.mark.parametrize(
    "formula_number, roots_of",
    [
        pytest.param(_ELLIPTIC_FUNCTION_NUMBER, _elliptic_function_roots, id="elliptic_function"),
        pytest.param(_SIGMA_FUNCTION_NUMBER, _sigma_function_roots, id="sigma_function"),
    ],
)
def test_formula_changes_sign_next_to_its_roots(formula_number, roots_of, c):
    """At ``2^-44`` of the interval's width on both sides of the first, the middle and the last root, every candidate is
    nonzero, with opposite signs."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        for root_at_c_0 in roots_of(*candidate.id.param_values):
            root = root_at_c_0 + c
            distance = max((candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT, 2.0 * math.ulp(root))
            value_left, value_right = candidate.xc_fun(root - distance, c), candidate.xc_fun(root + distance, c)
            assert min(value_left, value_right) < 0.0 < max(value_left, value_right), (candidate.id, root)


def test_zeta_function_changes_sign_at_its_roots():
    """In the first, the middle and the last period of the interval, the zeta function's formula changes sign within
    1e-14 of a root of ``zeta``, relatively to x."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_ZETA_FUNCTION_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        n1, n2, q1, *_ = candidate.id.param_values
        for j in {n2, n2 + n1 // 2, n2 + n1}:
            next_pole = 2.0 * (j + 1.0)
            left, right = floats_next_to_root(candidate, 2.0 * j, math.nextafter(next_pole, -math.inf), c=0.0)
            with mpmath.workdps(_MPMATH_DIGITS):
                margin = 1e-14 * mpmath.mpf(right)
                assert mpmath_weierstrass_zeta(left - margin, q1) > 0.0, (candidate.id, j)
                assert mpmath_weierstrass_zeta(right + margin, q1) < 0.0, (candidate.id, j)


# ==================================================================================================
#  At the poles
# ==================================================================================================
@pytest.mark.parametrize(
    "formula_number, highest_abs_value",
    [
        pytest.param(_ELLIPTIC_FUNCTION_NUMBER, 2.0**121, id="elliptic_function"),
        pytest.param(_ZETA_FUNCTION_NUMBER, 2.0**61, id="zeta_function"),
    ],
)
def test_formula_is_finite_at_its_poles(formula_number, highest_abs_value):
    """At and next to the first, the middle and the last pole in or next to its interval, every candidate is finite.

    The formula stays 2^-60 away from a pole, where ``p`` is about 2^120 and ``zeta`` about 2^60.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    offsets = [0.0, *(side * offset for side in (-1.0, 1.0) for offset in (5e-324, 2.0**-61, 2.0**-60, 2.0**-52))]

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        first_index, last_index = math.floor(0.5 * candidate.a), math.floor(0.5 * candidate.b)
        for index in {first_index, (first_index + last_index) // 2, last_index}:
            for c in (0.0, 2.0**-60, -(2.0**-60), 0.1, -0.1):
                for offset in offsets:
                    value = candidate.xc_fun(2.0 * index + c + offset, c)
                    assert abs(value) <= highest_abs_value, (candidate.id, index, c, offset)
