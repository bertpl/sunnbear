"""These tests cover these properties of the formulas of the Weierstrass functions:

- the agreement with mpmath next to their roots;
- the sign changes of the zeta function at its roots;
- the finite values at their poles.
"""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems
from tests.problems.helpers.roots_of_candidates import floats_next_to_root
from tests.utils.math_functions.special_functions.mpmath_weierstrass_elliptic_functions import (
    mpmath_weierstrass_zeta,
)

from .mpmath_comparison_specs import (
    weierstrass_elliptic_function_in_mpmath,
    weierstrass_sigma_function_in_mpmath,
)

_ELLIPTIC_FUNCTION_NUMBER = (2, 7, 12, 1)
_ZETA_FUNCTION_NUMBER = (2, 7, 12, 2)
_SIGMA_FUNCTION_NUMBER = (2, 7, 12, 3)
_MPMATH_DIGITS = 60


# ==================================================================================================
#  Agreement with mpmath
# ==================================================================================================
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
    for candidate in load_fixed_test_problems(formula):
        d = candidate.id.param_values[2]
        r = d if d > 0.0 else 1.0 + d
        for relative_offset in (-1e-3, -1e-7, -1e-12, 1e-12, 1e-7, 1e-3):
            x = r * (1.0 + relative_offset) + c
            expected = float(weierstrass_elliptic_function_in_mpmath(x, c, *candidate.id.param_values))
            value_at_next_float = float(
                weierstrass_elliptic_function_in_mpmath(math.nextafter(x, math.inf), c, *candidate.id.param_values)
            )
            is_next_to_2nd_root = d < 0.0 and abs(x - c - (1.0 - d)) < 0.1 * abs(x - c - r)
            if is_next_to_2nd_root:
                abs_tolerance = abs(value_at_next_float - expected)
            else:
                abs_tolerance = 0.0
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=abs_tolerance), (candidate.id, x)


@pytest.mark.parametrize("c", [0.0, 0.1, -0.1])
def test_sigma_function_keeps_its_relative_precision_next_to_its_roots(c):
    """At the 3 floats nearest to each root ``2*j + c``, the sigma function's formula agrees with mpmath, within a
    relative 1e-12 near 0, and within the relative accuracy of `weierstrass_sigma` far from 0."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_SIGMA_FUNCTION_NUMBER)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        n1, n2, *_ = candidate.id.param_values
        for j in range(int(n2), int(n2 + 2.0 * n1) + 1):
            root = 2.0 * j + c
            for x in (math.nextafter(root, -math.inf), root, math.nextafter(root, math.inf)):
                with mpmath.workdps(_MPMATH_DIGITS):
                    if mpmath.mpf(x) - c == 2 * j:
                        expected = 0.0
                    else:
                        expected = float(weierstrass_sigma_function_in_mpmath(x, c, *candidate.id.param_values))
                tolerance = max(1e-12, 5e-12 * (x / 42.0) ** 2)
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=tolerance, abs=0.0), (candidate.id, x)


# ==================================================================================================
#  Next to a root
# ==================================================================================================
def test_zeta_function_changes_sign_at_its_roots():
    """In the first, the middle and the last period of the interval, the zeta function's formula changes sign within
    1e-14 of a root of ``zeta``, relatively to x.

    Far from the origin, a root lies so close to the pole left of it that an x-value smaller than the root by a relative
    1e-14 would lie left of the pole. On each side of the root, the test then evaluates ``zeta`` at a distance of half
    the gap between the pole and the root.

    Still farther from the origin, no float lies between the pole and the root, so the test can't judge that root. The
    test fails if more than half of the test problems have such a root, because it would then check too little.
    """
    # --- arrange ----------------------
    candidates = load_fixed_test_problems(FormulaRegistry.formula_from_number(_ZETA_FUNCTION_NUMBER))

    # --- act / assert -----------------
    ids_not_fully_judged = set()
    for candidate in candidates:
        n1, n2, q1, *_ = candidate.id.param_values
        for j in {n2, n2 + n1 // 2, n2 + n1}:
            pole, next_pole = 2.0 * j, 2.0 * (j + 1.0)
            left, right = floats_next_to_root(candidate, pole, math.nextafter(next_pole, -math.inf), c=0.0)
            if left == pole:
                ids_not_fully_judged.add(candidate.id)
                continue
            with mpmath.workdps(_MPMATH_DIGITS):
                margin = min(1e-14 * mpmath.mpf(right), 0.5 * (mpmath.mpf(left) - pole))
                assert mpmath_weierstrass_zeta(left - margin, q1) > 0.0, (candidate.id, j)
                assert mpmath_weierstrass_zeta(right + margin, q1) < 0.0, (candidate.id, j)
    assert len(ids_not_fully_judged) <= len(candidates) / 2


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
    """Every fixed test problem is finite at and next to 3 poles: the first, the middle and the last pole in or next to
    its interval.

    The formula stays 2^-60 away from a pole, where ``p`` is about 2^120 and ``zeta`` about 2^60.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    offsets = [0.0, *(side * offset for side in (-1.0, 1.0) for offset in (5e-324, 2.0**-61, 2.0**-60, 2.0**-52))]

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        first_index, last_index = math.floor(0.5 * candidate.a), math.floor(0.5 * candidate.b)
        for index in {first_index, (first_index + last_index) // 2, last_index}:
            for c in (0.0, 2.0**-60, -(2.0**-60), 0.1, -0.1):
                for offset in offsets:
                    value = candidate.xc_fun(2.0 * index + c + offset, c)
                    assert abs(value) <= highest_abs_value, (candidate.id, index, c, offset)
