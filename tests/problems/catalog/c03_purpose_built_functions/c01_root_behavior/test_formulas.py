"""These tests cover these properties of the formulas of root behavior (category 3.1):

- the ratio of the 2 slopes of `SplitSlopeLinear`;
- the linear term that keeps each formula that has 1 root and raises a function to a power nonzero next to that root;
- the sign changes of `SawtoothPower` at its roots, and the published function that it generalizes;
- the agreement of `SplitGrowingPower`, `SelfRootFunction` and `XDependentSplitPowerLinear` with mpmath on both sides
  of their roots;
- the sign of the sine formulas, which is the sign of their sine, so that they have its roots;
- the agreement of `XDependentSignedPowerSine` and `XDependentSplitPowerSine` with mpmath around their lowest, middle
  and highest root, and of `SignedPowerTopologistsSine` around its highest root;
- the jump of `LineWithDiscontinuousRoot`: ``c`` moves it, and the formula's parameters set the 2 steps and the
  value at the jump.
"""

import math

import mpmath
import numpy as np
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.math_functions import TINY_LINEAR_TERM_SLOPE
from tests.problems.helpers.mpmath_comparison import assert_agrees_with_mpmath


# ==================================================================================================
#  Split slope, split power and signed-power tanh
# ==================================================================================================
def test_split_slope_linear_has_the_ratio_1_plus_w_between_its_2_slopes():
    """At every candidate of `SplitSlopeLinear`, the function rises ``1 + w`` times as fast right of its root as left of
    it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((3, 1, 1, 1))
    c, h = 0.25, 0.5

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        [w] = candidate.id.param_values
        rise_right, rise_left = candidate.xc_fun(c + h, c), -candidate.xc_fun(c - h, c)
        assert rise_right / rise_left == pytest.approx(1.0 + w, rel=1e-12), candidate.id


@pytest.mark.parametrize(
    "formula_number, compute_root",
    [
        pytest.param((3, 1, 1, 2), lambda c, q_pos, q_neg: c / (2.0 + q_pos), id="split_power_linear"),
        pytest.param((3, 1, 1, 3), lambda c, *_: c, id="split_power_serpentine"),
        pytest.param((3, 1, 1, 4), lambda c, *_: c, id="x_dependent_split_power_linear"),
        pytest.param((3, 1, 3, 2), lambda c, p, z0, b: b * c, id="self_root_function"),
        pytest.param((3, 1, 4, 1), lambda c, *_: c, id="signed_power_tanh"),
        pytest.param((3, 1, 4, 3), lambda c, *_: c, id="split_growing_power"),
    ],
)
@pytest.mark.parametrize("c", [0.3, -0.7])
def test_a_power_formula_with_1_root_is_0_at_its_root_and_nonzero_next_to_it(formula_number, compute_root, c):
    """At every candidate of the listed formulas, each of which has 1 root and raises a function to a power, the
    function is 0 at that root, negative at the float just below it and positive at the float just above it, even where
    a power underflows to 0.

    Both values of ``c`` put the root away from 0. Next to a root at 0 the floats lie so close together that the
    linear term underflows too.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = compute_root(c, *candidate.id.param_values)
        assert candidate.xc_fun(root, c) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, -math.inf), c) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, math.inf), c) > 0.0, candidate.id


# ==================================================================================================
#  X-dependent split power - linear
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 0.5, -0.9])
@pytest.mark.parametrize("s", [1e-3, 0.3, 3.0, 10.0])
def test_x_dependent_split_power_linear_agrees_with_mpmath(s, c):
    """`XDependentSplitPowerLinear` agrees with an mpmath evaluation of the formula in its class docstring."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number((3, 1, 1, 4)).build_candidate((s,))

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return the split power of ``u`` with the powers ``h(x)`` below the root and ``1/h(x)`` above it."""
        u = x - mpmath.mpf(c)
        h = mpmath.exp(mpmath.mpf(s) * x)
        power = h if u < 0 else 1 / h
        return mpmath.sign(u) * abs(u) ** power + mpmath.mpf(TINY_LINEAR_TERM_SLOPE) * u

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=c, reference=reference)


# ==================================================================================================
#  Split growing power
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
@pytest.mark.parametrize(
    "param_values",
    [
        pytest.param((1e-10, 1.0, 0.1), id="nearly-linear"),
        pytest.param((0.1, 1.0, 0.5), id="growth-from-the-bounds"),
        pytest.param((1.0, 1e-4, 0.2), id="growth-close-to-the-root"),
        pytest.param((2.0, 1e-8, 1.0), id="equal-sides"),
        pytest.param((10.0, 1.0, 0.1), id="underflow-next-to-the-root"),
    ],
)
def test_split_growing_power_agrees_with_mpmath(param_values, c):
    """`SplitGrowingPower` agrees with an mpmath evaluation of the split power that its class docstring defines."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number((3, 1, 4, 3)).build_candidate(param_values)
    w, d, alpha = (mpmath.mpf(value) for value in param_values)

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return ``sign(u)*abs(u)^g`` plus the linear term, with the power ``g`` of the side on which x lies."""
        u = x - mpmath.mpf(c)
        growth_rate = w if u > 0 else alpha * w
        g = 1 + growth_rate * mpmath.log(1 + d / abs(u))
        return mpmath.sign(u) * abs(u) ** g + mpmath.mpf(TINY_LINEAR_TERM_SLOPE) * u

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=c, reference=reference)


# ==================================================================================================
#  Self-root function
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 0.25, -0.25])
@pytest.mark.parametrize(
    "param_values",
    [
        pytest.param((0.04, 0.0, 1.0), id="root-at-the-jump"),
        pytest.param((1.0, 0.0, 1.0), id="root-at-the-jump-with-limit-and-underflow"),
        pytest.param((1.0, 1.0, 1e-10), id="nearly-linear"),
        pytest.param((0.1, 1.0, 0.5), id="smooth-without-the-jump"),
        pytest.param((1.0, 1.0, 2.0), id="smooth-with-the-jump-in-the-interval"),
        pytest.param((100.0, 1.0, 100.0), id="highest-p-and-b"),
    ],
)
def test_self_root_function_agrees_with_mpmath(param_values, c):
    """`SelfRootFunction` agrees with an mpmath evaluation of the formula in its class docstring."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number((3, 1, 3, 2)).build_candidate(param_values)
    p, z0, b = param_values
    root = b * c

    def signed_power(z: mpmath.mpf, power: mpmath.mpf) -> mpmath.mpf:
        """Return ``sign(z)*abs(z)^power``, which is 0 at ``z = 0``."""
        if z != 0:
            return mpmath.sign(z) * abs(z) ** power
        else:
            return mpmath.mpf(0)

    def g(z: mpmath.mpf) -> mpmath.mpf:
        """Return the signed power of ``z`` with the power ``signed_power(z, -p)``, limited to at least -10^10."""
        return max(signed_power(z, signed_power(z, -mpmath.mpf(p))), mpmath.mpf(-(10**10)))

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return ``g(z0 + u) - g(z0)`` plus the linear term."""
        u = x - mpmath.mpf(root)
        return g(z0 + u) - g(mpmath.mpf(z0)) + mpmath.mpf(TINY_LINEAR_TERM_SLOPE) * u

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=root, reference=reference)


# ==================================================================================================
#  Sawtooth power
# ==================================================================================================
def test_sawtooth_power_changes_sign_at_the_roots_of_sampled_teeth():
    """At every candidate of `SawtoothPower`, the function is negative just below and positive just above the root
    ``(k + c)/(n + 1)`` of a tooth ``k``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((3, 1, 4, 2))
    c = 0.05

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n, _ = candidate.id.param_values
        # only a tooth with ``abs(k - c*n) < (n + 1)/2`` reaches 0, and these values of k all lie within that range
        for k in {0, round(0.2 * n), -round(0.2 * n)}:
            root, step = (k + c) / (n + 1.0), 1e-6 / (n + 1.0)
            assert candidate.xc_fun(root - step, c) < 0.0, (candidate.id, k)
            assert candidate.xc_fun(root + step, c) > 0.0, (candidate.id, k)


def test_sawtooth_power_contains_the_published_sawtooth_cube():
    """At ``n = 100``, ``p = 3`` and ``c = 1/20``, 8 times `SawtoothPower` equals the published function at ``c = 0``,
    as the formula's note states."""
    # --- arrange ----------------------
    sawtooth_power = FormulaRegistry.formula_from_number((3, 1, 4, 2)).build_candidate((100.0, 3.0))
    [published_sawtooth_cube] = FormulaRegistry.formula_from_number((1, 1, 10, 23)).build_all_candidates()
    xs = np.linspace(-1.0, 1.0, 1237)  # none lies at a jump, where rounding decides which tooth x is on

    # --- act --------------------------
    values = [8.0 * sawtooth_power.xc_fun(float(x), 0.05) for x in xs]
    published_values = [published_sawtooth_cube.xc_fun(float(x), 0.0) for x in xs]

    # --- assert -----------------------
    assert values == pytest.approx(published_values, rel=1e-9, abs=1e-12)


# ==================================================================================================
#  Sines
# ==================================================================================================
@pytest.mark.parametrize("formula_number", [(3, 1, 2, 1), (3, 1, 2, 2), (3, 1, 2, 3), (3, 1, 2, 4)])
def test_a_sine_formula_has_the_sign_of_its_sine(formula_number):
    """At every candidate of the sine formulas, and at 3 values of ``c`` up to ``pi/2`` from 0, the function has the
    sign of ``g = sin(0.5*pi*n*x - c)`` at x-values across the interval, so it has the ``n`` roots of ``g``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    xs = np.linspace(-1.0, 1.0, 201)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n = candidate.id.param_values[0]
        for c in (-1.5, 0.0, 1.5):
            signs = [math.copysign(1.0, candidate.xc_fun(float(x), c)) for x in xs]
            expected_signs = [math.copysign(1.0, math.sin(0.5 * math.pi * n * float(x) - c)) for x in xs]
            assert signs == expected_signs, (candidate.id, c)


@pytest.mark.parametrize("c", [0.0, 0.4, -1.2])
@pytest.mark.parametrize("which_root", ["lowest", "middle", "highest"])
@pytest.mark.parametrize(
    "param_values",
    [
        pytest.param((5.0, 3.0), id="few-roots"),
        pytest.param((3.0, 5.0), id="large-s"),
        pytest.param((5.0, 10.0), id="highest-s"),
        pytest.param((129.0, 1.0), id="many-roots"),
        pytest.param((7.0, 1e-3), id="nearly-a-plain-sine"),
    ],
)
@pytest.mark.parametrize(
    "formula_number, compute_power",
    [
        pytest.param((3, 1, 2, 3), lambda g, h: h, id="x_dependent_signed_power_sine"),
        pytest.param((3, 1, 2, 4), lambda g, h: h if g < 0 else 1 / h, id="x_dependent_split_power_sine"),
    ],
)
def test_an_x_dependent_power_sine_agrees_with_mpmath(formula_number, compute_power, param_values, which_root, c):
    """`XDependentSignedPowerSine` and `XDependentSplitPowerSine` agree with an mpmath evaluation of the formula in
    their class docstrings, around the lowest, the middle and the highest of their roots.

    The reference computes the sine's argument in float64, as the formula does: next to a root at an x-value other than
    0, rounding that argument changes ``g`` by far more than the tolerance of `assert_agrees_with_mpmath`.
    """
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate(param_values)
    n, s = param_values
    # the roots of g lie at x = (2*k + 2*c/pi)/n, for k from -(n - 1)/2 to (n - 1)/2 at every c between -pi/2 and pi/2
    k = {"lowest": -(n - 1.0) / 2.0, "middle": 0.0, "highest": (n - 1.0) / 2.0}[which_root]
    root = (2.0 * k + 2.0 * c / math.pi) / n

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return ``sign(g)*abs(g)^power`` plus the linear term, where ``power`` is the formula's power at ``x`` for
        this ``g``."""
        g = mpmath.sin(mpmath.mpf(0.5 * math.pi * n * float(x) - c))
        power = compute_power(g, mpmath.exp(mpmath.mpf(s) * x))
        return mpmath.sign(g) * abs(g) ** power + mpmath.mpf(TINY_LINEAR_TERM_SLOPE) * g

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=root, reference=reference)


@pytest.mark.parametrize("c", [0.0, 0.4, -1.2])
@pytest.mark.parametrize(
    "param_values",
    [
        pytest.param((0.0625, 1.0), id="steepest-roots"),
        pytest.param((0.99, 3.0), id="steep-roots-power-close-to-1"),
        pytest.param((1.5, 17.0), id="flat-roots-power-close-to-1"),
        pytest.param((32.0, 512.0), id="flattest-roots-highest-k"),
    ],
)
def test_signed_power_topologists_sine_agrees_with_mpmath(param_values, c):
    """`SignedPowerTopologistsSine` agrees with an mpmath evaluation of the formula in its class docstring, around its
    highest root.

    The reference computes the sine's argument in float64, as the formula does: next to a root, rounding that argument
    changes ``g`` by far more than the tolerance of `assert_agrees_with_mpmath`.
    """
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number((3, 1, 2, 5)).build_candidate(param_values)
    p, k = param_values
    # the roots of g lie where 1/x - c is a multiple of pi; at every c between -pi/2 and pi/2, the highest root in the
    # interval is the one where 1/x - c is (2*k - 1)*pi
    root = 1.0 / ((2.0 * k - 1.0) * math.pi + c)

    def reference(x: mpmath.mpf) -> mpmath.mpf:
        """Return ``sign(g)*abs(g)^p`` plus the linear term, with ``g = -1`` at ``x = 0``."""
        if x > 0:
            g = mpmath.sin(mpmath.mpf(1.0 / float(x) - c))
        else:
            g = mpmath.mpf(-1)
        return mpmath.sign(g) * abs(g) ** p + mpmath.mpf(TINY_LINEAR_TERM_SLOPE) * g

    # --- act / assert -----------------
    assert_agrees_with_mpmath(candidate, c=c, root=root, reference=reference)


# ==================================================================================================
#  Jump
# ==================================================================================================
@pytest.mark.parametrize("c", [-0.3, 0.0, 0.3])
def test_c_moves_the_jump_and_the_function_keeps_its_2_steps_beside_it(c):
    """At every candidate of `LineWithDiscontinuousRoot`, the function is negative and at most ``-alpha*d`` at the float
    below ``x = c``, ``beta*d`` at ``x = c``, and at least ``d`` at the float above it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((3, 1, 3, 1))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        alpha, beta, d = candidate.id.param_values
        value_below = candidate.xc_fun(math.nextafter(c, -math.inf), c)
        assert value_below < 0.0, candidate.id
        assert value_below <= -alpha * d, candidate.id
        assert candidate.xc_fun(c, c) == beta * d, candidate.id
        assert candidate.xc_fun(math.nextafter(c, math.inf), c) >= d, candidate.id
