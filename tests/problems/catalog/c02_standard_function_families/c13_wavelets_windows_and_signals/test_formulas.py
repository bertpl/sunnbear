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
#  Damped oscillation and wavelets against mpmath
# ==================================================================================================
def _mpmath_damped_oscillation(x, zeta, *_):
    """Return the damped oscillation at the level 0."""
    return mpmath.exp(-zeta * x) * mpmath.cos(x)


def _mpmath_ricker_wavelet(x, *_):
    """Return the Ricker wavelet."""
    return (1 - x**2) * mpmath.exp(-(x**2) / 2)


def _mpmath_morlet_wavelet(x, omega, *_):
    """Return the real part of the Morlet wavelet, without its small constant."""
    return mpmath.cos(omega * x) * mpmath.exp(-(x**2) / 2)


@pytest.mark.parametrize(
    "formula_number, mpmath_function, param_values, x_values, rtol",
    [
        pytest.param(
            (2, 13, 4),
            _mpmath_damped_oscillation,
            (1.0, 0.0, 256.0),
            (0.5, 3.0, 100.0, 256.0),
            1e-13,
            id="damped_oscillation_fast_decay",
        ),
        pytest.param(
            (2, 13, 4),
            _mpmath_damped_oscillation,
            (2.0**-20, 0.0, 2.0**28),
            (1.0, 1e4, 12345678.9, 2.0**28),
            1e-13,
            id="damped_oscillation_many_waves",
        ),
        pytest.param(
            (2, 13, 5),
            _mpmath_ricker_wavelet,
            (0.0, 0.0, 26.0),
            (0.0, 0.5, 1.0 - 1e-12, 1.0 + 1e-12, 1.75, 6.0, 26.0),
            1e-13,
            id="ricker_wavelet",
        ),
        pytest.param(
            (2, 13, 6),
            _mpmath_morlet_wavelet,
            (5.0, 0.0, 26.0),
            (0.1, 0.7, 2.0, 10.0, 26.0),
            1e-12,
            id="morlet_wavelet_low_frequency",
        ),
        pytest.param(
            (2, 13, 6),
            _mpmath_morlet_wavelet,
            (40.0, 0.0, 26.0),
            (0.1, 0.7, 2.0, 10.0, 26.0),
            1e-12,
            id="morlet_wavelet_high_frequency",
        ),
    ],
)
def test_formula_at_level_0_agrees_with_mpmath(formula_number, mpmath_function, param_values, x_values, rtol):
    """At the level 0, the formula is within the relative error `rtol` of mpmath, also next to a root and after much
    decay."""
    # --- arrange ----------------------
    parametrized_fun = FormulaRegistry.formula_from_number(formula_number).parametrized_fun

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for x in x_values:
            expected = float(mpmath_function(*map(mpmath.mpf, (x, *param_values))))
            assert parametrized_fun(x, 0.0, *param_values) == pytest.approx(expected, rel=rtol, abs=0.0), x


# ==================================================================================================
#  Damped oscillation and Morlet wavelet
# ==================================================================================================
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
        # the widest intervals hold too many multiples of the half period to test them all, so only those next to both
        # bounds are tested
        for k in {*range(min(100, n_multiples)), *range(max(0, n_multiples - 100), n_multiples)}:
            value = candidate.xc_fun(k * half_period, 0.0)
            if k % 2 == 0:
                assert value > 0.0, (candidate.id, k)
            else:
                assert value < 0.0, (candidate.id, k)


# ==================================================================================================
#  Ricker wavelet
# ==================================================================================================
def test_ricker_wavelet_changes_sign_next_to_its_root():
    """At ``c = 0``, every candidate of `RickerWavelet` has opposite signs at a relative distance of 1e-14 below and
    above its root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 13, 5))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, _, _ = candidate.id.param_values
        # The root follows from the Lambert W function: from its principal branch for a root before the bottom of the
        # dip, and from its other real branch for a root after it.
        if d >= 0.0:
            branch, sign_below_root = 0, 1.0
        else:
            branch, sign_below_root = -1, -1.0
        with mpmath.workdps(MPMATH_DIGITS):
            # with v = (1 - u^2)/2, the equation (1 - u^2)*exp(-u^2/2) = d is v*exp(v) = d*exp(1/2)/2
            v = mpmath.lambertw(d * mpmath.exp(mpmath.mpf(1) / 2) / 2, branch).real
            root = float(mpmath.sqrt(1 - 2 * v))
        assert sign_below_root * candidate.xc_fun(root * (1.0 - 1e-14), 0.0) > 0.0, candidate.id
        assert sign_below_root * candidate.xc_fun(root * (1.0 + 1e-14), 0.0) < 0.0, candidate.id
