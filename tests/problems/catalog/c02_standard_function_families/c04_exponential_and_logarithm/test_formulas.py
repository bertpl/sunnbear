"""`Exponential`, `LambertWEquation`, `GompertzFunction`, `BinaryEntropyFunction` and `LambertWFunction` keep full
precision next to their roots, and `Logarithm` maps its bounds to -1 and 1 for every ``d``.
"""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position


@pytest.mark.parametrize(
    "formula_number, c",
    [((2, 4, 1), 0.0), ((2, 4, 1), 0.05), ((2, 4, 1), -0.07), ((2, 4, 4), 0.05), ((2, 4, 4), -0.07)],
)
def test_exponential_and_gompertz_function_have_the_sign_of_x_minus_c_next_to_their_roots(formula_number, c):
    """`Exponential` and `GompertzFunction` are 0 at their root ``x = c`` and have the sign of ``x - c`` at the floats
    next to the root, also where the root of `GompertzFunction` lies where the Gompertz curve is close to 1.

    The test leaves out ``c = 0`` for `GompertzFunction`: next to a root at 0 the floats are subnormal, and the function
    underflows to 0 there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        assert candidate.xc_fun(c, c) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(c, -math.inf), c) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(c, math.inf), c) > 0.0, candidate.id


@pytest.mark.parametrize("c", [0.0, 0.5, -0.5])
def test_logarithm_is_minus_1_plus_c_and_1_plus_c_at_its_bounds_and_0_at_its_root(c):
    """For every ``d``, `Logarithm` takes these values, each to within 1e-15:

    - ``-1 + c`` at ``x = d``;
    - ``1 + c`` at ``x = 1``;
    - 0 at its root ``x = d^((1 + c)/2)``.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 4, 2))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d = candidate.a
        root = d ** ((1.0 + c) / 2.0)
        assert candidate.xc_fun(d, c) == pytest.approx(-1.0 + c, abs=1e-15), candidate.id
        assert candidate.xc_fun(1.0, c) == pytest.approx(1.0 + c, abs=1e-15), candidate.id
        assert candidate.xc_fun(root, c) == pytest.approx(0.0, abs=1e-15), candidate.id


def test_lambert_w_equation_has_the_sign_of_x_minus_its_root_next_to_its_root():
    """At ``c = 0``, `LambertWEquation` is 0 at its root ``x = d - 1`` and has the sign of x minus the root at the
    floats next to the root, also for a small ``d``, where the root lies next to the minimum of ``u*exp(u)``, with
    ``u = x - d*c``.

    Only at ``c = 0`` is the root exactly a float: ``parametrized_fun`` computes ``r`` as the same float ``d - 1`` that
    the test passes as x, so ``u - r`` is exactly 0. For any other ``c``, ``x - d*c`` is rounded.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 4, 3))
    c = 0.0

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, _ = candidate.id.param_values
        root = d - 1.0 + d * c
        assert candidate.xc_fun(root, c) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, -math.inf), c) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, math.inf), c) > 0.0, candidate.id


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
def test_binary_entropy_function_agrees_with_mpmath(c):
    """Away from its root, `BinaryEntropyFunction` agrees with mpmath to a relative error of 1e-12; at a distance of
    ``10^-9`` from the root, the relative error is at most 1e-9.

    At that distance, the difference of 2 float64 values of the entropy would be mostly rounding error for a root next
    to the maximum.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 4, 5))

    def exact_value(x, d):
        """Return ``H(y) - H(r)`` in mpmath."""
        with mpmath.workdps(60):
            r = mpmath.mpf(0.5 - d)
            y = mpmath_shifted_or_stretched_position(x, c, 0.5 - d, 1.0)
            entropy_at_y, entropy_at_r = (-p * mpmath.log(p) - (1 - p) * mpmath.log(1 - p) for p in (y, r))
            return float(entropy_at_y - entropy_at_r)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, _ = candidate.id.param_values
        root = 0.5 - d + c
        for x in (0.301, 0.5 * (candidate.a + root), 0.5):
            if abs(x - root) > 1e-3:
                assert candidate.xc_fun(x, c) == pytest.approx(exact_value(x, d), rel=1e-12), (candidate.id, x)
        for x in (root - 1e-9, root + 1e-9):
            assert candidate.xc_fun(x, c) == pytest.approx(exact_value(x, d), rel=1e-9), (candidate.id, x)


@pytest.mark.parametrize("c_over_d", [0.0, 0.1])
def test_lambert_w_function_changes_sign_next_to_its_root(c_over_d):
    """At a distance of 4 floats on each side of its root, `LambertWFunction` has the sign that its branch implies: it
    rises through the root on the main branch, and falls through it on the 2nd branch.

    The exact root is ``v*exp(v)`` with ``v = d - 1 - c``. Taking the float nearest to -1/e as the start of the branches
    moves the root by less than 1 float.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 4, 6))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, _ = candidate.id.param_values
        c = c_over_d * d
        with mpmath.workdps(40):
            v = mpmath.mpf(d - c) - 1
            root = float(v * mpmath.exp(v))
        distance = 4.0 * math.ulp(root)
        slope_sign = math.copysign(1.0, d)
        assert slope_sign * candidate.xc_fun(root - distance, c) < 0.0, candidate.id
        assert slope_sign * candidate.xc_fun(root + distance, c) > 0.0, candidate.id
