"""`Exponential`, `LambertWEquation`, `GompertzFunction` and `BinaryEntropyFunction` keep full precision next to their
roots, and `Logarithm` maps its bounds to -1 and 1 for every ``d``.
"""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry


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
    """`BinaryEntropyFunction` is within 1e-12 of mpmath's value, relatively, away from its root, and within 1e-9 at
    ``10^-9`` on each side of it, where the difference of 2 float64 values of the entropy would be mostly rounding error
    for a root next to the maximum."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 4, 5))

    def exact_value(x, d):
        """Return ``H(y) - H(r)`` in mpmath, with ``y`` as x stretched about the end 0 or the end 1 of the domain."""
        with mpmath.workdps(60):
            x, c_, r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(0.5 - d)
            if c > 0.0:
                y = x * r / (r + c_)
            else:
                y = 1 - (1 - x) * (1 - r) / (1 - r - c_)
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
