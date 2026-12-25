import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import daubechies_d4_scaling_function, daubechies_d4_wavelet

# mpmath has neither function, but it computes the reference values with this many decimal digits.
_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 300
# These are the documented error bounds of the 2 functions. The errors come from rounding in sums and products only, so
# the bounds are the same on every platform.
_SCALING_FUNCTION_ERROR_BOUND = 2e-14
_WAVELET_ERROR_BOUND = 3e-14
_SQRT_3 = math.sqrt(3.0)


def _refinement_coefficients() -> tuple[mpmath.mpf, ...]:
    """Return the 4 coefficients of the refinement equation in mpmath."""
    sqrt_3 = mpmath.sqrt(3)
    return ((1 + sqrt_3) / 4, (3 + sqrt_3) / 4, (3 - sqrt_3) / 4, (1 - sqrt_3) / 4)


def _mpmath_scaling_function(x: float | mpmath.mpf) -> mpmath.mpf:
    """Return ``phi(x)`` in mpmath, by applying the refinement equation until every argument is an integer.

    The refinement equation doubles its argument, so the arguments reach an integer for each float64 ``x``.
    """
    coefficients = _refinement_coefficients()
    known_values = {mpmath.mpf(1): (1 + mpmath.sqrt(3)) / 2, mpmath.mpf(2): (1 - mpmath.sqrt(3)) / 2}

    def evaluate_phi(argument: mpmath.mpf) -> mpmath.mpf:
        """Return ``phi(argument)``, and keep it in `known_values`."""
        if not 0 < argument < 3:
            return mpmath.mpf(0)
        if argument not in known_values:
            known_values[argument] = mpmath.fsum(
                coefficient * evaluate_phi(2 * argument - k) for k, coefficient in enumerate(coefficients)
            )
        return known_values[argument]

    return evaluate_phi(mpmath.mpf(x))


def _mpmath_wavelet(x: float) -> mpmath.mpf:
    """Return ``psi(x)`` in mpmath, as its sum of 4 values of ``phi``."""
    coefficients = _refinement_coefficients()
    return mpmath.fsum(
        (-1) ** k * coefficients[3 - k] * _mpmath_scaling_function(2 * mpmath.mpf(x) - k) for k in range(4)
    )


_ARGUMENT_DRAWS = {
    "across the support": lambda rng: rng.uniform(0.0, 3.0),
    "next to the integers and half-integers": lambda rng: (
        0.5 * rng.randint(1, 5) + rng.choice([-1.0, 1.0]) * rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(3, 50)
    ),
    "next to 0": lambda rng: rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(1, 200),
}


@pytest.mark.parametrize("draw_name", list(_ARGUMENT_DRAWS))
@pytest.mark.parametrize(
    "function, mpmath_function, error_bound",
    [
        pytest.param(
            daubechies_d4_scaling_function,
            _mpmath_scaling_function,
            _SCALING_FUNCTION_ERROR_BOUND,
            id="scaling_function",
        ),
        pytest.param(daubechies_d4_wavelet, _mpmath_wavelet, _WAVELET_ERROR_BOUND, id="wavelet"),
    ],
)
def test_functions_agree_with_the_refinement_equation_in_mpmath(function, mpmath_function, error_bound, draw_name):
    """Each function is within its documented error of the refinement equation's value in mpmath."""
    # --- arrange ----------------------
    rng = random.Random(draw_name)
    arguments = [_ARGUMENT_DRAWS[draw_name](rng) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            assert abs(mpmath.mpf(function(x)) - mpmath_function(x)) <= error_bound, x


@pytest.mark.parametrize("exponent", [10, 40, 100, 300])
def test_scaling_function_keeps_its_relative_accuracy_next_to_0(exponent):
    """Next to 0, where ``phi`` falls to 0, `daubechies_d4_scaling_function` stays within a relative error of 1e-12."""
    # --- arrange ----------------------
    x = 1.5 * 2.0**-exponent
    with mpmath.workdps(_MPMATH_DIGITS):
        expected = float(_mpmath_scaling_function(x))

    # --- act / assert -----------------
    assert daubechies_d4_scaling_function(x) == pytest.approx(expected, rel=1e-12, abs=0.0)


def _random_fractions_with_exact_integer_shifts() -> list[float]:
    """Return random multiples of 2^-50 in ``[0, 1)``, whose sums with 1 to 5 are exact in float64."""
    rng = random.Random(0)
    return [rng.randrange(2**50) * 2.0**-50 for _ in range(_N_RANDOM_ARGUMENTS)]


def test_plain_and_weighted_sums_of_integer_shifts_of_the_scaling_function_are_1_and_y():
    """For ``0 <= y < 1``, the sum of ``phi(y + j)`` over j = 0, 1, 2 is 1, and that of ``(m - j)*phi(y + j)`` is ``y``.

    ``m = (3 - sqrt(3))/2`` is the integral of ``x*phi(x)``. Neither sum uses the refinement equation, which gives
    the reference values of the other tests.
    """
    # --- arrange ----------------------
    m = 0.5 * (3.0 - _SQRT_3)

    # --- act / assert -----------------
    for y in _random_fractions_with_exact_integer_shifts():
        values = [daubechies_d4_scaling_function(y + j) for j in range(3)]
        assert math.fsum(values) == pytest.approx(1.0, rel=0.0, abs=3e-14), y
        assert math.fsum((m - j) * value for j, value in enumerate(values)) == pytest.approx(y, rel=0.0, abs=5e-14), y


def test_samples_of_the_wavelet_have_2_vanishing_moments():
    """For ``0 <= y < 1``, the sums of ``psi((y + j)/2)`` and of ``j*psi((y + j)/2)`` over j = 0, …, 5 are 0."""
    # --- act / assert -----------------
    for y in _random_fractions_with_exact_integer_shifts():
        values = [daubechies_d4_wavelet(0.5 * (y + j)) for j in range(6)]
        assert math.fsum(values) == pytest.approx(0.0, abs=5e-14), y
        assert math.fsum(j * value for j, value in enumerate(values)) == pytest.approx(0.0, abs=2e-13), y


@pytest.mark.parametrize(
    "function, x, expected",
    [
        (daubechies_d4_scaling_function, 0.5, (2.0 + _SQRT_3) / 4.0),
        (daubechies_d4_scaling_function, 1.0, (1.0 + _SQRT_3) / 2.0),
        (daubechies_d4_scaling_function, 1.5, 0.0),
        (daubechies_d4_scaling_function, 2.0, (1.0 - _SQRT_3) / 2.0),
        (daubechies_d4_scaling_function, 2.5, (2.0 - _SQRT_3) / 4.0),
        (daubechies_d4_wavelet, 0.5, -0.25),
        (daubechies_d4_wavelet, 1.0, (1.0 - _SQRT_3) / 2.0),
        (daubechies_d4_wavelet, 1.5, _SQRT_3),
        (daubechies_d4_wavelet, 2.0, -(1.0 + _SQRT_3) / 2.0),
        (daubechies_d4_wavelet, 2.5, 0.25),
    ],
)
def test_functions_at_the_integers_and_half_integers(function, x, expected):
    """At the integers and half-integers inside ``(0, 3)``, each function has its known value."""
    assert function(x) == pytest.approx(expected, rel=0.0, abs=2e-15)


@pytest.mark.parametrize("function", [daubechies_d4_scaling_function, daubechies_d4_wavelet])
def test_functions_are_0_outside_their_support_and_nan_for_nan(function):
    """Each function is exactly 0 at 0, at 3 and beyond them, also at infinity, and NaN for NaN."""
    # --- act / assert -----------------
    for x in (-math.inf, -1.0, -5e-324, 0.0, 3.0, 3.5, 2.0**60, math.inf):
        assert function(x) == 0.0, x
    assert math.isnan(function(math.nan))
