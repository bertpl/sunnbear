"""The formulas of the Tukey window, the damped oscillation and the Ricker and Morlet wavelets agree with mpmath and
change sign at their roots.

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
#  Damped oscillation and Morlet wavelet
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


@pytest.mark.parametrize("omega", [5.0, 40.0])
def test_morlet_wavelet_agrees_with_mpmath(omega):
    """At the level 0, `MorletWavelet` is within a relative error of 1e-12 of mpmath, also where the waves have faded by
    a factor of about 10^147."""
    # --- arrange ----------------------
    parametrized_fun = FormulaRegistry.formula_from_number((2, 13, 6)).parametrized_fun

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for x in (0.1, 0.7, 2.0, 10.0, 26.0):
            u = mpmath.mpf(x)
            expected = float(mpmath.cos(omega * u) * mpmath.exp(-(u**2) / 2))
            assert parametrized_fun(x, 0.0, omega, 0.0, 26.0) == pytest.approx(expected, rel=1e-12, abs=0.0), x


@pytest.mark.parametrize(
    "formula_number, angular_frequency_of",
    [
        pytest.param((2, 13, 4), lambda param_values: 1.0, id="damped_oscillation"),
        pytest.param((2, 13, 6), lambda param_values: param_values[0], id="morlet_wavelet"),
    ],
)
def test_wave_changes_sign_at_each_zero_of_its_cosine(formula_number, angular_frequency_of):
    """At the level 0 and ``c = 0``, every candidate alternates in sign at the multiples of half a period of its cosine,
    which lie between the cosine's zeros."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidates = [candidate for candidate in formula.build_all_candidates() if candidate.id.param_values[1] == 0.0]

    # --- act / assert -----------------
    for candidate in candidates:
        half_period = math.pi / angular_frequency_of(candidate.id.param_values)
        n_multiples = int(candidate.b / half_period) + 1
        # the widest intervals hold too many multiples of pi to test them all, so only those next to both bounds are
        # tested
        for k in {*range(min(100, n_multiples)), *range(max(0, n_multiples - 100), n_multiples)}:
            value = candidate.xc_fun(k * half_period, 0.0)
            if k % 2 == 0:
                assert value > 0.0, (candidate.id, k)
            else:
                assert value < 0.0, (candidate.id, k)


# ==================================================================================================
#  Ricker wavelet
# ==================================================================================================
def test_ricker_wavelet_agrees_with_mpmath():
    """At the level 0, `RickerWavelet` is within a relative error of 1e-13 of mpmath, also next to its root at 1 and far
    out on its tail."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number((2, 13, 5)).build_candidate((0.0, 0.0, 26.0))

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for x in (0.0, 0.5, 1.0 - 1e-12, 1.0 + 1e-12, 1.75, 6.0, 26.0):
            x_squared = mpmath.mpf(x) ** 2
            expected = float((1 - x_squared) * mpmath.exp(-x_squared / 2))
            assert candidate.xc_fun(x, 0.0) == pytest.approx(expected, rel=1e-13, abs=0.0), x


def test_ricker_wavelet_changes_sign_next_to_its_root():
    """At ``c = 0``, every candidate of `RickerWavelet` has opposite signs at a relative distance of 1e-14 below and
    above its root.

    With ``v = (1 - u^2)/2``, the equation ``(1 - u^2)*exp(-u^2/2) = d`` is ``v*exp(v) = d*exp(1/2)/2``, so ``v`` is a
    value of the Lambert W function: on its principal branch for a root before the bottom of the dip, and on its other
    real branch for a root after it.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 13, 5))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, _, _ = candidate.id.param_values
        if d >= 0.0:
            branch, sign_below_root = 0, 1.0
        else:
            branch, sign_below_root = -1, -1.0
        with mpmath.workdps(MPMATH_DIGITS):
            v = mpmath.lambertw(d * mpmath.exp(mpmath.mpf(1) / 2) / 2, branch).real
            root = float(mpmath.sqrt(1 - 2 * v))
        assert sign_below_root * candidate.xc_fun(root * (1.0 - 1e-14), 0.0) > 0.0, candidate.id
        assert sign_below_root * candidate.xc_fun(root * (1.0 + 1e-14), 0.0) < 0.0, candidate.id
