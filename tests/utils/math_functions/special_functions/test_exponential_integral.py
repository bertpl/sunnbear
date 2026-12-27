import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import exponential_integral_ei, exponential_integral_ei_difference
from sunnbear._core.utils.math_functions.special_functions import exponential_integral_taylor_coefficients

_MPMATH_DIGITS = 60
# A difference with |offset| down to 2^-60 times |r| cancels about 18 digits of the 2 values of Ei, so the differences
# need more digits.
_MPMATH_DIGITS_FOR_DIFFERENCES = 100
_N_RANDOM_ARGUMENTS = 300
# `exponential_integral_ei` calls functions of the platform's math library, such as `math.exp`, whose errors differ
# between platforms; the bound leaves 1 ulp of margin above the 4 ulps that `exponential_integral_ei` documents.
_EXPONENTIAL_INTEGRAL_EI_ULPS = 5.0


# Each entry draws random arguments from 1 range of `exponential_integral_ei`; the module docstring of
# `exponential_integral` describes the ranges.
_EI_ARGUMENT_DRAWS = {
    "-E1 from Boost's approximation, down to -745": lambda rng: rng.uniform(-745.0, -1.0),
    "-E1 from the Taylor series, on [-1, -0.5]": lambda rng: rng.uniform(-1.0, -0.5),
    "-E1 from Boost's approximation, on (-0.5, 0)": lambda rng: -rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(2, 60),
    "Boost's form, on (0, 3)": lambda rng: rng.uniform(1.0, 2.0) * 2.0 ** rng.randint(-60, 0),
    "Boost's form, next to the zero": lambda rng: (
        0.3725074107813666 * (1.0 + rng.choice([-1.0, 1.0]) * rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(3, 52))
    ),
    "the Taylor series, on [3, 6]": lambda rng: rng.uniform(3.0, 6.0),
    "Boost's approximation, up to 716": lambda rng: rng.uniform(6.0, 716.0),
}


@pytest.mark.parametrize("draw_name", list(_EI_ARGUMENT_DRAWS))
def test_exponential_integral_ei_agrees_with_mpmath(draw_name):
    """`exponential_integral_ei` is within `_EXPONENTIAL_INTEGRAL_EI_ULPS` of mpmath's value over each range, also next
    to its zero."""
    # --- arrange ----------------------
    rng = random.Random(draw_name)
    arguments = [_EI_ARGUMENT_DRAWS[draw_name](rng) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            exact = mpmath.ei(x)
            assert abs(mpmath.mpf(exponential_integral_ei(x)) - exact) <= _EXPONENTIAL_INTEGRAL_EI_ULPS * math.ulp(
                float(exact)
            ), x


@pytest.mark.parametrize(
    "x, expected",
    [
        (0.0, -math.inf),
        (math.nan, math.nan),
        (717.0, math.inf),
        (math.inf, math.inf),
        (-750.0, 0.0),
        (-math.inf, 0.0),
    ],
)
def test_exponential_integral_ei_at_its_singularity_and_special_values(x, expected):
    """`exponential_integral_ei` is minus infinity at its singularity, infinite where it overflows, 0 where it
    underflows, and NaN for NaN."""
    assert exponential_integral_ei(x) == pytest.approx(expected, abs=0.0, nan_ok=True)


@pytest.mark.parametrize("r_low, r_high", [(-500.0, -1.0), (-1.0, -1e-6), (1e-6, 1.0), (1.0, 50.0), (50.0, 700.0)])
def test_exponential_integral_ei_difference_keeps_its_relative_accuracy(r_low, r_high):
    """`exponential_integral_ei_difference` is within 1e-14 of mpmath's ``Ei(r + offset) - Ei(r)``, relatively, plus the
    effect of rounding ``r + offset`` to float64 where ``|offset|`` is large, also where ``offset`` is many orders of
    magnitude below ``r`` and on the near-flat approach to 0 toward minus infinity.

    Where ``|offset|`` exceeds ``|r|/8`` or 1, the function evaluates ``Ei`` at the float64 nearest to ``r + offset``;
    there, the rounding of ``r + offset`` moves the result by up to ``Ei'(r + offset)`` times half an ulp of ``r +
    offset``.
    """
    # --- arrange ----------------------
    rng = random.Random(r_low)
    arguments = []
    while len(arguments) < _N_RANDOM_ARGUMENTS:
        r = rng.uniform(r_low, r_high)
        offset = rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-60.0, 1.0) * abs(r)
        if r * (r + offset) > 0.0 and -500.0 < r + offset < 700.0:
            arguments.append((offset, r))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for offset, r in arguments:
            x = mpmath.mpf(r) + mpmath.mpf(offset)
            exact = mpmath.ei(x) - mpmath.ei(r)
            rounding_effect = mpmath.exp(x) / abs(x) * math.ulp(r + offset)
            error = abs(mpmath.mpf(exponential_integral_ei_difference(offset, r)) - exact)
            assert error <= 1e-14 * abs(exact) + rounding_effect, (offset, r)


@pytest.mark.parametrize(
    "offset, r, expected",
    [
        (0.0, 2.0, 0.0),
        (0.5, 0.0, math.inf),
        (math.nan, 0.5, math.nan),
        (0.5, math.nan, math.nan),
        (-0.5, 0.5, math.inf),
    ],
)
def test_exponential_integral_ei_difference_at_the_singularity_and_special_values(offset, r, expected):
    """`exponential_integral_ei_difference` is 0 for ``offset = 0``, infinite where ``r`` or ``r + offset`` is the
    singularity, and NaN for NaN."""
    assert abs(exponential_integral_ei_difference(offset, r)) == pytest.approx(expected, abs=0.0, nan_ok=True)


def _taylor_coefficients(kind: str, center: float, n: int) -> list[mpmath.mpf]:
    """Return the first `n` Taylor coefficients of ``Ei`` (`kind` "ei") or ``E1`` (`kind` "e1") about `center`."""
    if kind == "ei":
        value = mpmath.ei(center)
        exp_series = [mpmath.exp(center) / mpmath.factorial(k) for k in range(n)]
    else:
        value = mpmath.e1(center)
        exp_series = [-mpmath.exp(-center) * (-1) ** k / mpmath.factorial(k) for k in range(n)]
    reciprocal = [(-1) ** k / mpmath.mpf(center) ** (k + 1) for k in range(n)]
    derivative_series = [mpmath.fsum(exp_series[j] * reciprocal[k - j] for j in range(k + 1)) for k in range(n - 1)]
    return [value] + [derivative_series[k] / (k + 1) for k in range(n - 1)]


@pytest.mark.parametrize(
    "kind, center, coefficients",
    [
        ("ei", 3.75, exponential_integral_taylor_coefficients.EI_TAYLOR_COEFFICIENTS_AT_3_75),
        ("ei", 5.25, exponential_integral_taylor_coefficients.EI_TAYLOR_COEFFICIENTS_AT_5_25),
        ("e1", 0.625, exponential_integral_taylor_coefficients.E1_TAYLOR_COEFFICIENTS_AT_0_625),
        ("e1", 0.875, exponential_integral_taylor_coefficients.E1_TAYLOR_COEFFICIENTS_AT_0_875),
    ],
)
def test_taylor_coefficients_are_the_mpmath_values(kind, center, coefficients):
    """Each table of Taylor coefficients holds the float64 values of mpmath's coefficients."""
    # --- arrange ----------------------
    with mpmath.workdps(80):
        expected = [float(a) for a in _taylor_coefficients(kind, center, len(coefficients))]

    # --- assert -----------------------
    assert list(coefficients) == expected
