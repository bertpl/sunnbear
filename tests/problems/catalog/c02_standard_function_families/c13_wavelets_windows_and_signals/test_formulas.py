"""The formulas of the windows, the damped oscillation and the Ricker and Morlet wavelets agree with mpmath and change
sign at their roots.

The tests of `daubechies_d4` cover the Daubechies D4 scaling function and wavelet.
"""

import math
from fractions import Fraction

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.presentations import presentation_of_shipped_formula

# mpmath computes the reference values with this many decimal digits.
MPMATH_DIGITS = 50

# The published coefficients w0, w1, ... of each window of `CosineSumWindow`, as exact fractions.
COSINE_SUM_COEFFICIENTS = {
    window: tuple(Fraction(coefficient) for coefficient in coefficients)
    for window, coefficients in {
        1: ("0.5", "0.5"),  # Hann
        2: ("0.42", "0.5", "0.08"),  # Blackman
        3: ("0.355768", "0.487396", "0.144232", "0.012604"),  # Nuttall (with a continuous 1st derivative)
        4: ("0.35875", "0.48829", "0.14128", "0.01168"),  # Blackman-Harris (4 terms)
        5: ("0.3635819", "0.4891775", "0.1365995", "0.0106411"),  # Blackman-Nuttall
        6: ("7938/18608", "9240/18608", "1430/18608"),  # exact Blackman
        7: ("0.54", "0.46"),  # Hamming
        8: ("0.21557895", "0.41663158", "0.277263158", "0.083578947", "0.006947368"),  # flat top
    }.items()
}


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
#  Windows, damped oscillation and wavelets against mpmath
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


def _mpmath_cosine_sum_window(x, window, *_):
    """Return the cosine-sum window at ``abs(x) <= 1/2``, as the sum of its cosines."""
    coefficients = COSINE_SUM_COEFFICIENTS[int(window)]
    return mpmath.fsum(
        mpmath.mpf(w.numerator) / w.denominator * mpmath.cos(2 * mpmath.pi * k * x) for k, w in enumerate(coefficients)
    )


def _mpmath_kaiser_window(x, beta, *_):
    """Return the Kaiser window at ``abs(x) <= 1``."""
    return mpmath.besseli(0, beta * mpmath.sqrt(1 - x**2)) / mpmath.besseli(0, beta)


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
        *(
            pytest.param(
                (2, 13, 7),
                _mpmath_cosine_sum_window,
                (float(window), 0.0, 1.0),
                (0.0, 0.1, 0.3, 0.45, *(0.5 - 2.0**-exponent for exponent in (6, 10, 20, 40, 53))),
                1e-13,
                id=f"cosine_sum_window_{window}",
            )
            for window in COSINE_SUM_COEFFICIENTS
        ),
        *(
            pytest.param(
                (2, 13, 8),
                _mpmath_kaiser_window,
                (beta, 0.0, 1.0),
                (0.0, 1e-9, 0.01, 0.4, 0.99, *(1.0 - 2.0**-exponent for exponent in (10, 20, 40, 53)), 1.0),
                1e-13,
                id=f"kaiser_window_{beta:g}",
            )
            for beta in (2.0**-5, 1.0, 8.6, 100.0)
        ),
        pytest.param(
            (2, 13, 8),
            _mpmath_kaiser_window,
            (2.0**20, 0.0, 1.0),
            (0.0, 1e-4, 1e-3, 0.01),
            1e-13,
            id="kaiser_window_extremely_narrow",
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
        # The root follows from the Lambert W function: from its main branch for a root before the bottom of the
        # dip, and from its 2nd branch for a root after it.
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


# ==================================================================================================
#  Cosine-sum and Kaiser windows
# ==================================================================================================
@pytest.mark.parametrize("window", COSINE_SUM_COEFFICIENTS)
def test_cosine_sum_window_has_the_height_of_its_published_coefficients_at_its_center_and_its_end(window):
    """The coefficients of a window add up to 1 within the accuracy of their decimals. At the window's end, f at the
    level 0 is the alternating sum of the coefficients, computed exactly and then rounded once."""
    # --- arrange ----------------------
    parametrized_fun = FormulaRegistry.formula_from_number((2, 13, 7)).parametrized_fun
    coefficients = COSINE_SUM_COEFFICIENTS[window]

    # --- act --------------------------
    value_at_center = parametrized_fun(0.0, 0.0, float(window), 0.0, 1.0)
    value_at_end = parametrized_fun(0.5, 0.0, float(window), 0.0, 1.0)

    # --- assert -----------------------
    assert abs(sum(coefficients) - 1) < 5e-9
    assert value_at_center == pytest.approx(float(sum(coefficients)), rel=1e-14, abs=0.0)
    assert value_at_end == float(sum(coefficients[0::2]) - sum(coefficients[1::2]))


def test_cosine_sum_window_shows_its_published_coefficients():
    """The table in the presentation's notes shows the coefficients of each window, and its value at its ends."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 13, 7))
    table = next(note for note in presentation_of_shipped_formula(formula).rendered_notes if "{array}" in note)
    rows = table.split(r"\hline")[1].split(r"\end{array}")[0].split(r"\\")

    # --- act --------------------------
    shown_values_per_window = {}
    for row in rows:
        window, _, *shown_values = row.split("&")
        shown_values_per_window[int(window)] = [Fraction(shown_value.strip()) for shown_value in shown_values]

    # --- assert -----------------------
    expected_values_per_window = {}
    for window, published_coefficients in COSINE_SUM_COEFFICIENTS.items():
        coefficients = [*published_coefficients, *[Fraction(0)] * (5 - len(published_coefficients))]
        value_at_end = sum(coefficients[0::2]) - sum(coefficients[1::2])
        expected_values_per_window[window] = [*coefficients, value_at_end]
    assert shown_values_per_window == expected_values_per_window


@pytest.mark.parametrize(
    "formula_number, first_param_value, window_end",
    [
        *(pytest.param((2, 13, 7), float(window), 0.5, id=f"cosine_sum_window_{window}") for window in (4, 5, 6, 7)),
        *(pytest.param((2, 13, 8), beta, 1.0, id=f"kaiser_window_{beta:g}") for beta in (2.0**-5, 1.0, 8.0)),
    ],
)
def test_window_changes_sign_in_the_jump_at_its_end(formula_number, first_param_value, window_end):
    """For a level below the height of the jump, f is positive at the window's end and ``-d`` at the next float."""
    # --- arrange ----------------------
    d = 2.0**-20
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate((first_param_value, d, 2.0))

    # --- act / assert -----------------
    assert candidate.xc_fun(math.nextafter(window_end, 0.0), 0.0) > 0.0
    assert candidate.xc_fun(window_end, 0.0) > 0.0
    assert candidate.xc_fun(math.nextafter(window_end, math.inf), 0.0) == -d


@pytest.mark.parametrize(
    "formula_number, mpmath_function, first_param_value, window_end, d",
    [
        *(
            pytest.param(
                (2, 13, 7), _mpmath_cosine_sum_window, float(window), 0.5, d, id=f"cosine_sum_window_{window}-{d:g}"
            )
            for window in COSINE_SUM_COEFFICIENTS
            for d in (0.3, 0.95)
        ),
        *(
            pytest.param(
                (2, 13, 7), _mpmath_cosine_sum_window, float(window), 0.5, d, id=f"cosine_sum_window_{window}-{d:g}"
            )
            for window in (1, 2, 3, 8)
            for d in (2.0**-40, 2.0**-10)
        ),
        *(
            pytest.param((2, 13, 8), _mpmath_kaiser_window, beta, 1.0, d, id=f"kaiser_window_{beta:g}-{d:g}")
            for beta in (64.0, 2.0**20)
            for d in (2.0**-40, 0.3, 0.95)
        ),
    ],
)
def test_window_changes_sign_next_to_its_exact_root(formula_number, mpmath_function, first_param_value, window_end, d):
    """For a level on the window's flank, f changes sign within a relative distance of 1e-13 of its exact root."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate((first_param_value, d, 2.0))

    # --- act --------------------------
    # bisection down to 2 adjacent floats: f is positive at x_below_root, and not at x_above_root
    x_below_root, x_above_root = 0.0, window_end
    while math.nextafter(x_below_root, math.inf) < x_above_root:
        x_middle = 0.5 * (x_below_root + x_above_root)
        if candidate.xc_fun(x_middle, 0.0) > 0.0:
            x_below_root = x_middle
        else:
            x_above_root = x_middle

    # --- assert -----------------------
    with mpmath.workdps(MPMATH_DIGITS):
        assert mpmath_function(mpmath.mpf(x_below_root * (1.0 - 1e-13)), mpmath.mpf(first_param_value)) > d
        assert mpmath_function(mpmath.mpf(x_above_root * (1.0 + 1e-13)), mpmath.mpf(first_param_value)) < d
