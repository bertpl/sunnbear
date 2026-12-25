"""The formulas of the Tukey window and the damped oscillation agree with mpmath and change sign at their roots.

The tests of `daubechies_d4` cover the Daubechies D4 scaling function and wavelet.
"""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

# mpmath computes the reference values with this many decimal digits.
MPMATH_DIGITS = 50


# ==================================================================================================
#  Tukey window
# ==================================================================================================
def test_tukey_window_changes_sign_within_a_few_floats_of_its_root():
    """At ``c = 0``, `TukeyWindow` is positive 4 floats below each candidate's root and negative 4 floats above it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 13, 1))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        alpha, d, _ = candidate.id.param_values
        with mpmath.workdps(MPMATH_DIGITS):
            root = float(mpmath.mpf(1) / 2 - alpha * mpmath.asin(mpmath.sqrt(d)) / mpmath.pi)
        assert candidate.xc_fun(math.nextafter(root, -math.inf, steps=4), 0.0) > 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, math.inf, steps=4), 0.0) < 0.0, candidate.id


@pytest.mark.parametrize("alpha", [2.0**-4, 0.3, 1.0])
def test_tukey_window_keeps_its_relative_accuracy_at_the_foot_of_the_taper(alpha):
    """Down to 2^-30 from the window's end, `TukeyWindow` agrees with ``(1 + cos(.))/2``, the usual form of the taper,
    computed in mpmath. In float64, the 1 and the cosine of that form cancel."""
    # --- arrange ----------------------
    d = 2.0**-1000  # it is far below the rounding error of every value of the window here
    candidate = FormulaRegistry.formula_from_number((2, 13, 1)).build_candidate((alpha, d, 1.0))

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for exponent in (6, 10, 20, 30):
            x = 0.5 - 2.0**-exponent
            distance_from_flat_top = mpmath.mpf(x) - (1 - mpmath.mpf(alpha)) / 2
            expected = float((1 + mpmath.cos(2 * mpmath.pi / alpha * distance_from_flat_top)) / 2)
            assert candidate.xc_fun(x, 0.0) == pytest.approx(expected, rel=1e-14, abs=0.0), x


# ==================================================================================================
#  Damped oscillation
# ==================================================================================================
@pytest.mark.parametrize(
    "zeta, b, x_values",
    [
        pytest.param(1.0, 256.0, (0.5, 3.0, 100.0, 256.0), id="fast_decay"),
        pytest.param(2.0**-20, 2.0**28, (1.0, 1e4, 12345678.9, 2.0**28), id="many_waves"),
    ],
)
def test_damped_oscillation_agrees_with_mpmath(zeta, b, x_values):
    """At the level 0, `DampedOscillation` is within a relative error of 1e-13 of mpmath, also after many waves and much
    decay."""
    # --- arrange ----------------------
    parametrized_fun = FormulaRegistry.formula_from_number((2, 13, 4)).parametrized_fun

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for x in x_values:
            expected = float(mpmath.exp(-mpmath.mpf(zeta) * x) * mpmath.cos(mpmath.mpf(x)))
            assert parametrized_fun(x, 0.0, zeta, 0.0, b) == pytest.approx(expected, rel=1e-13, abs=0.0), x


def test_damped_oscillation_changes_sign_at_each_zero_of_the_cosine():
    """At the level 0 and ``c = 0``, every candidate of `DampedOscillation` alternates in sign at the multiples of pi,
    which lie between the zeros of the cosine."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 13, 4))
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[1] == 0.0]

    # --- act / assert -----------------
    for candidate in candidates:
        n_multiples = int(candidate.b / math.pi) + 1
        # the widest intervals hold too many multiples of pi to test them all, so only those next to both bounds are
        # tested
        for k in {*range(min(100, n_multiples)), *range(max(0, n_multiples - 100), n_multiples)}:
            value = candidate.xc_fun(k * math.pi, 0.0)
            if k % 2 == 0:
                assert value > 0.0, (candidate.id, k)
            else:
                assert value < 0.0, (candidate.id, k)
