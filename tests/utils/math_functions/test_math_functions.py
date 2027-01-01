import itertools
import math
import statistics
import struct

import mpmath
import pytest

from sunnbear._core.utils import math_functions
from sunnbear._core.utils.math_functions import (
    HIGHEST_LOG_SCALE_SMOOTH_NOISE_FREQUENCY,
    TINY_LINEAR_TERM_SLOPE,
    abs_value_difference,
    argument_minus_sine,
    bessel_i0_scaled,
    bessel_j0,
    bessel_j1,
    bessel_y0,
    bessel_y1,
    centered_uniform_noise,
    csch,
    distributions,
    elementary_functions,
    expm1_minus_argument,
    finance,
    is_subtraction_free_of_cancellation,
    log1p_minus_argument,
    log_scale_smooth_noise,
    logistic,
    noise,
    normal_cdf,
    normal_cdf_complement,
    normal_cdf_difference,
    normal_density,
    normal_log_cdf,
    normal_log_cdf_derivative,
    normal_log_cdf_plus_half_square,
    normal_log_cdf_ratio,
    normal_mills_ratio,
    normal_noise,
    real_root,
    sech,
    sign,
    signed_power,
    smooth_uniform_noise,
    softplus,
    softplus_difference,
    special_functions,
    split_power,
    split_slope,
    tiny_linear_term,
    topologists_sine,
    topologists_sine_maximum_x,
    uniform_noise,
)

# _BESSEL_X_VALUES reach each range of the Bessel functions: tiny, up to 5, from 5 to 10, and above 10;
# 2.4048255576957727 is the first zero of J0.
_BESSEL_X_VALUES = [1e-9, 2e-6, 0.5, 2.4048255576957727, 4.99, 5.5, 9.99, 10.5, 31.4, 60.0]


@pytest.mark.parametrize(
    "value, expected",
    [(-2.5, -1.0), (0.0, 0.0), (-0.0, 0.0), (3.0, 1.0)],
)
def test_sign(value, expected):
    """`sign` returns -1, 0 or 1 for a negative, zero or positive value."""
    assert sign(value) == expected


def test_sign_of_nan_is_nan():
    """`sign` returns NaN for NaN."""
    assert math.isnan(sign(math.nan))


@pytest.mark.parametrize("x, p, expected", [(2.0, 3.0, 8.0), (-2.0, 2.0, -4.0), (-0.25, 0.5, -0.5)])
def test_signed_power_keeps_the_sign(x, p, expected):
    """The signed power is the power of ``abs(x)`` with the sign of ``x``, also for a power that is not an integer."""
    assert signed_power(x, p) == expected


@pytest.mark.parametrize("x, expected", [(0.5, 0.125), (-0.25, -0.5)])
def test_split_power_has_1_power_per_side(x, expected):
    """The split power raises a negative argument to `p_neg` and a positive one to `p_pos`, in a sign-preserving way."""
    assert split_power(x, p_neg=0.5, p_pos=3.0) == expected


@pytest.mark.parametrize("p", [-1.0, 0.0, 0.5, 2.0, math.inf])
def test_signed_power_and_split_power_are_0_at_0_for_every_power(p):
    """The signed power and the split power return 0 at ``x = 0``, also where ``0^p`` is 1 or infinite."""
    assert signed_power(0.0, p) == 0.0
    assert split_power(0.0, p_neg=p, p_pos=p) == 0.0


@pytest.mark.parametrize("x, expected", [(0.5, 1.5), (-0.5, -1.0), (0.0, 0.0)])
def test_split_slope_bends_at_0(x, expected):
    """The split slope has its 1st slope for a negative argument, its 2nd for a positive one, and is 0 at 0."""
    assert split_slope(x, slope_neg=2.0, slope_pos=3.0) == expected


@pytest.mark.parametrize("x, phase", [(0.3, 0.0), (0.3, 1.2), (1e-299, -0.4), (2.0, 0.7)])
def test_topologists_sine_is_the_sine_of_1_over_x_minus_the_phase(x, phase):
    """`topologists_sine` is ``sin(1/x - phase)`` wherever ``x`` is at least 1e-300."""
    # --- act / assert -----------------
    assert topologists_sine(x, phase) == math.sin(1.0 / x - phase)


@pytest.mark.parametrize("x", [0.0, -0.0, -0.5, -math.inf, 1e-301, 5e-324])
def test_topologists_sine_is_minus_1_at_and_below_0_and_where_1_over_x_exceeds_its_limit(x):
    """`topologists_sine` is -1 for every ``x`` below 1e-300, which includes ``x <= 0`` and every ``x`` at which ``1/x``
    overflows."""
    # --- act / assert -----------------
    assert topologists_sine(x, 0.3) == -1.0


@pytest.mark.parametrize("k", [1.0, 2.0, 17.0, 512.0])
def test_topologists_sine_is_1_at_its_maximum(k):
    """`topologists_sine` with the phase 0 is 1 at ``topologists_sine_maximum_x(k)``."""
    # --- act / assert -----------------
    assert topologists_sine(topologists_sine_maximum_x(k), 0.0) == pytest.approx(1.0, abs=1e-12)


def test_topologists_sine_maximum_x_counts_the_maxima_from_the_right():
    """`topologists_sine_maximum_x` returns ``2/pi`` for the 1st maximum and ``2/(5*pi)`` for the 2nd."""
    # --- act / assert -----------------
    assert topologists_sine_maximum_x(1.0) == pytest.approx(2.0 / math.pi, rel=1e-15)
    assert topologists_sine_maximum_x(2.0) == pytest.approx(2.0 / (5.0 * math.pi), rel=1e-15)


def test_tiny_linear_term_is_lost_next_to_a_term_of_ordinary_size():
    """The tiny linear term is 2^-918 times its argument, and adding the term to 1 changes nothing."""
    assert TINY_LINEAR_TERM_SLOPE == 2.0**-918
    assert tiny_linear_term(-0.5) == -0.5 * TINY_LINEAR_TERM_SLOPE
    assert 1.0 + tiny_linear_term(1.0) == 1.0


@pytest.mark.parametrize(
    "minuend, subtrahend, expected",
    [(4.0, 3.0, True), (3.0, 4.0, True), (4.0, 3.1, False), (-4.0, -3.1, False), (1.0, -1.0, True), (0.0, 0.0, False)],
)
def test_a_subtraction_is_free_of_cancellation_at_a_difference_of_at_least_a_quarter(minuend, subtrahend, expected):
    """The subtraction is free of cancellation if the 2 values differ by at least a quarter of the larger one."""
    # --- act / assert -----------------
    assert is_subtraction_free_of_cancellation(minuend, subtrahend) is expected


@pytest.mark.parametrize(
    "value, n, expected",
    [(-8.0, 3, -2.0), (27.0, 3, 27.0 ** (1 / 3)), (0.0, 5, 0.0), (-32.0, 5, -2.0)],
)
def test_real_root(value, n, expected):
    """`real_root` is negative for a negative value, and the power `value**(1/n)` exactly for the others."""
    assert real_root(value, n) == expected


@pytest.mark.parametrize(
    "bessel_function, order, kind",
    [(bessel_j0, 0, "j"), (bessel_j1, 1, "j"), (bessel_y0, 0, "y"), (bessel_y1, 1, "y")],
)
@pytest.mark.parametrize("x", _BESSEL_X_VALUES)
def test_bessel_function_agrees_with_mpmath(bessel_function, order, kind, x):
    """Each Bessel function is within 2E-15 of mpmath's value in each of its ranges.

    The bound is relative where that value exceeds 1 in magnitude, and absolute elsewhere.
    """
    # --- arrange ----------------------
    with mpmath.workdps(40):
        if kind == "j":
            expected = float(mpmath.besselj(order, x))
        else:
            expected = float(mpmath.bessely(order, x))

    # --- act --------------------------
    value = bessel_function(x)

    # --- assert -----------------------
    assert abs(value - expected) <= 2e-15 * max(1.0, abs(expected))


# _Y_VALUES reach both signs and both tails, up to where the functions would overflow if computed naively.
_Y_VALUES = [-800.0, -40.0, -3.7, -0.2, 0.0, 0.2, 3.7, 40.0, 800.0]
# _DIFFERENCE_ARGUMENTS pair a y with steps dy next to 0, where the 2 values nearly cancel, and far from 0.
_DIFFERENCE_ARGUMENTS = [
    (y, dy) for y in (-30.0, -5.0, -0.7, 0.0, 0.3, 4.0, 30.0) for dy in (-20.0, -1.5, -1e-9, 1e-15, 2e-6, 0.8, 25.0)
]


def _mpmath_normal_cdf_difference(y, dy):
    """Return ``Phi(y + dy) - Phi(y)`` in mpmath from the tail on the side of ``y``, so that it keeps its digits."""
    if y >= 0:
        return mpmath.ncdf(-y) - mpmath.ncdf(-(y + dy))
    else:
        return mpmath.ncdf(y + dy) - mpmath.ncdf(y)


def _mpmath_normal_log_cdf_ratio(y, dy):
    """Return ``log(Phi(y + dy)/Phi(y))`` in mpmath, as log1p of the difference over ``Phi(y)`` where the ratio is close
    to 1, so that it keeps its digits, and as the difference of the 2 logarithms elsewhere."""
    ratio_minus_1 = _mpmath_normal_cdf_difference(y, dy) / mpmath.ncdf(y)
    if ratio_minus_1 > -0.5:
        return mpmath.log1p(ratio_minus_1)
    else:
        return mpmath.log(mpmath.ncdf(y + dy)) - mpmath.log(mpmath.ncdf(y))


@pytest.mark.parametrize(
    "function, mpmath_function",
    [
        (logistic, lambda y: 1 / (1 + mpmath.exp(-y))),
        (softplus, lambda y: mpmath.log(1 + mpmath.exp(y))),
        (normal_density, mpmath.npdf),
        (normal_cdf, mpmath.ncdf),
        (normal_cdf_complement, lambda y: mpmath.ncdf(-y)),
        (normal_log_cdf, lambda y: mpmath.log(mpmath.ncdf(y))),
        (normal_log_cdf_derivative, lambda y: mpmath.npdf(y) / mpmath.ncdf(y)),
    ],
)
@pytest.mark.parametrize("y", _Y_VALUES)
def test_function_of_y_agrees_with_mpmath(function, mpmath_function, y):
    """Each function of ``y`` is within 1e-14 of mpmath's value, relatively, and never overflows.

    `normal_cdf` underflows to 0 below about -38, as its value does in float64; `normal_log_cdf` does not.
    """
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath_function(mpmath.mpf(y)))

    # --- act --------------------------
    value = function(y)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-14, abs=0.0)


@pytest.mark.parametrize(
    "difference_function, mpmath_difference",
    [
        (softplus_difference, lambda y, dy: mpmath.log(1 + mpmath.exp(y + dy)) - mpmath.log(1 + mpmath.exp(y))),
        # mpmath takes the difference from the tail on the side of y, so that a difference of 2 values close to 1 keeps
        # its digits in mpmath too
        (lambda y, dy: normal_cdf_difference(dy, y), _mpmath_normal_cdf_difference),
        (lambda y, dy: normal_log_cdf_ratio(dy, y), _mpmath_normal_log_cdf_ratio),
        (abs_value_difference, lambda y, dy: abs(y + dy) - abs(y)),
    ],
)
@pytest.mark.parametrize("y, dy", _DIFFERENCE_ARGUMENTS)
def test_difference_agrees_with_mpmath(difference_function, mpmath_difference, y, dy):
    """Each difference function is within 1e-12 of mpmath's value, relatively, also where ``dy`` is so small that
    subtracting the 2 values in float64 would cancel every digit."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(mpmath_difference(mpmath.mpf(y), mpmath.mpf(dy)))

    # --- act --------------------------
    value = difference_function(y, dy)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-12, abs=1e-300)


@pytest.mark.parametrize(
    "difference_function",
    [
        softplus_difference,
        lambda y, dy: normal_cdf_difference(dy, y),
        lambda y, dy: normal_log_cdf_ratio(dy, y),
    ],
)
@pytest.mark.parametrize("y", [-3.7, -0.2, 0.0, 0.2, 3.7])
def test_difference_is_0_at_a_step_of_0_and_has_the_sign_of_the_step(difference_function, y):
    """Each difference function is exactly 0 at ``dy = 0``, and has the sign of ``dy`` next to it."""
    assert difference_function(y, 0.0) == 0.0
    assert difference_function(y, 1e-300) > 0.0
    assert difference_function(y, -1e-300) < 0.0


@pytest.mark.parametrize(
    "function, mpmath_function, argument",
    [
        *[
            (normal_mills_ratio, lambda z: mpmath.ncdf(-z) / mpmath.npdf(z), z)
            for z in [0.0, 0.2, 3.7, 5.7, 40.0, 800.0]
        ],
        *[
            (normal_log_cdf_plus_half_square, lambda y: mpmath.log(mpmath.ncdf(y)) + y * y / 2, y)
            for y in [0.0, -0.2, -3.7, -5.7, -40.0, -800.0]
        ],
        *[
            (expm1_minus_argument, lambda t: mpmath.expm1(t) - t, t)
            for t in [-30.0, -1.5, -1.0, -0.999, -1e-9, 0.0, 1e-12, 0.3, 0.999, 1.0, 2.5, 30.0]
        ],
    ],
)
def test_function_agrees_with_mpmath_on_both_sides_of_its_switch(function, mpmath_function, argument):
    """Each function is within 1e-14 of mpmath's value, relatively, on both sides of its switch of method:

    - `normal_mills_ratio`: to the continued fraction at ``z = 4*sqrt(2)``, about 5.66;
    - `normal_log_cdf_plus_half_square`: to the same continued fraction, at ``y = -4*sqrt(2)``;
    - `expm1_minus_argument`: from the Taylor series at ``|t| = 1``.
    """
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath_function(mpmath.mpf(argument)))

    # --- act --------------------------
    value = function(argument)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-14, abs=0.0)


@pytest.mark.parametrize("x", [-0.9, -0.5, -0.3, -1e-9, 0.0, 1e-9, 0.3, 0.5, 4.0])
def test_log1p_minus_argument_agrees_with_mpmath(x):
    """`log1p_minus_argument` is within 1e-15 of mpmath's value, relatively, on both sides of its switch at 0.5."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath.log1p(mpmath.mpf(x)) - mpmath.mpf(x))

    # --- act --------------------------
    value = log1p_minus_argument(x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-15, abs=0.0)


@pytest.mark.parametrize("x", [-1.0, -0.3, -1e-9, 0.0, 1e-9, 0.3, math.nextafter(1.0, 0.0), 1.0, 4.0, -100.0])
def test_argument_minus_sine_agrees_with_mpmath(x):
    """`argument_minus_sine` is within 2e-15 of mpmath's value, relatively, on both sides of its switch at 1."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(mpmath.mpf(x) - mpmath.sin(mpmath.mpf(x)))

    # --- act --------------------------
    value = argument_minus_sine(x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=2e-15, abs=0.0)


# _HYPERBOLIC_X_VALUES reach both signs, from close to 0 up to arguments at which cosh and sinh overflow, above about
# 710.5. At 800, sech and csch themselves underflow to 0.
_HYPERBOLIC_X_VALUES = [-800.0, -711.0, -40.0, -0.7, -1e-300, 1e-300, 1e-9, 0.7, 3.7, 40.0, 700.0, 711.0, 800.0]


@pytest.mark.parametrize(
    "function, mpmath_function, x",
    [
        *[(sech, mpmath.sech, x) for x in [0.0, *_HYPERBOLIC_X_VALUES]],
        *[(csch, mpmath.csch, x) for x in _HYPERBOLIC_X_VALUES],
    ],
)
def test_hyperbolic_secant_and_cosecant_agree_with_mpmath(function, mpmath_function, x):
    """`sech` and `csch` are within 1e-14 of mpmath's value, relatively, also where ``cosh`` and ``sinh`` overflow."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath_function(mpmath.mpf(x)))

    # --- act --------------------------
    value = function(x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-14, abs=0.0)


# _SCALED_BESSEL_I0_X_VALUES reach both Chebyshev series, on either side of 8, from 0 up to arguments at which I0 itself
# overflows, above about 714.
_SCALED_BESSEL_I0_X_VALUES = [0.0, 1e-9, 1e-3, 0.5, 2.0, 7.99, 8.0, 8.01, 30.0, 700.0, 1e4, 1e8, 1e300]


@pytest.mark.parametrize("x", _SCALED_BESSEL_I0_X_VALUES)
def test_scaled_bessel_i0_agrees_with_mpmath(x):
    """`bessel_i0_scaled` is within 1e-15 of mpmath's ``exp(-x)*I0(x)``, relatively, on both of its series."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath.besseli(0, x) * mpmath.exp(-x))

    # --- act --------------------------
    value = bessel_i0_scaled(x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-15)


@pytest.mark.parametrize("x", [-0.5, -7.0, -12.0])
def test_bessel_functions_of_the_first_kind_have_their_parity(x):
    """`bessel_j0`, `bessel_j1` and `bessel_i0_scaled` accept a negative argument: J0 and I0 are even, J1 is odd."""
    assert bessel_j0(x) == bessel_j0(-x)
    assert bessel_j1(x) == -bessel_j1(-x)
    assert bessel_i0_scaled(x) == bessel_i0_scaled(-x)


@pytest.mark.parametrize("bessel_function", [bessel_y0, bessel_y1])
def test_bessel_functions_of_the_second_kind_at_0_and_below(bessel_function):
    """Y0 and Y1 are minus infinity at 0 and NaN for a negative x."""
    assert bessel_function(0.0) == -math.inf
    assert math.isnan(bessel_function(-1.0))


# _NOISE_X_VALUES are 10^4 evenly spaced x-values, over which the noise must look like independent random draws; the
# standard error of a mean of 10^4 draws is 1% of their standard deviation.
_NOISE_X_VALUES = [i * 1e-3 - 5.0 for i in range(10_000)]


@pytest.mark.parametrize("noise_function", [uniform_noise, centered_uniform_noise, normal_noise])
def test_noise_depends_only_on_x(noise_function):
    """A noise function returns the same value for the same x, and different values for neighboring x-values."""
    # --- arrange ----------------------
    x = 0.37

    # --- act --------------------------
    values = [noise_function(x), noise_function(x), noise_function(math.nextafter(x, 1.0))]

    # --- assert -----------------------
    assert values[0] == values[1]
    assert values[0] != values[2]


def test_uniform_noise_is_spread_as_uniform_draws():
    """`uniform_noise` lies in [0, 1), with a uniform draw's mean 1/2 and variance 1/12, within 4 standard errors."""
    # --- act --------------------------
    values = [uniform_noise(x) for x in _NOISE_X_VALUES]

    # --- assert -----------------------
    assert all(0.0 <= value < 1.0 for value in values)
    assert statistics.mean(values) == pytest.approx(0.5, abs=0.012)
    assert statistics.pvariance(values) == pytest.approx(1 / 12, rel=0.036)


def test_centered_uniform_noise_is_the_uniform_noise_scaled_to_minus_1_to_1():
    """`centered_uniform_noise` is ``2*uniform_noise(x) - 1``, so it lies in [-1, 1)."""
    # --- act --------------------------
    values = [centered_uniform_noise(x) for x in _NOISE_X_VALUES]

    # --- assert -----------------------
    assert values == [2.0 * uniform_noise(x) - 1.0 for x in _NOISE_X_VALUES]
    assert all(-1.0 <= value < 1.0 for value in values)


def test_normal_noise_is_spread_as_standard_normal_draws():
    """`normal_noise` has a standard normal draw's mean 0 and standard deviation 1, within 4 standard errors."""
    # --- act --------------------------
    values = [normal_noise(x) for x in _NOISE_X_VALUES]

    # --- assert -----------------------
    assert statistics.mean(values) == pytest.approx(0.0, abs=0.04)
    assert statistics.pstdev(values) == pytest.approx(1.0, rel=0.03)


@pytest.mark.parametrize(
    "noise_function",
    [
        uniform_noise,
        centered_uniform_noise,
        normal_noise,
        smooth_uniform_noise,
        pytest.param(lambda x: log_scale_smooth_noise(x, 1.0), id="log_scale_smooth_noise"),
    ],
)
@pytest.mark.parametrize("x", [math.inf, -math.inf, math.nan])
def test_noise_of_a_non_finite_x_is_nan(noise_function, x):
    """A noise function returns NaN for an infinite or NaN x."""
    assert math.isnan(noise_function(x))


def _smooth_uniform_noise_at_60_digits(argument: mpmath.mpf) -> mpmath.mpf:
    """Return the smooth uniform noise's definition at 60 digits, from the code's noise values of the 2 integers."""
    lower_integer = mpmath.floor(argument)
    t = argument - lower_integer
    lower_value = mpmath.mpf(centered_uniform_noise(float(lower_integer) + 0.0))
    upper_value = mpmath.mpf(centered_uniform_noise(float(lower_integer) + 1.0))
    return lower_value + (upper_value - lower_value) * (3 * t**2 - 2 * t**3)


@pytest.mark.parametrize("x", [-1074.25, -37.999, -1.5, -0.25, 0.0, 0.5, 0.999999, 3.75, 1e6 + 0.125, 2.0**60])
def test_smooth_uniform_noise_agrees_with_mpmath(x):
    """`smooth_uniform_noise` equals its definition, evaluated with mpmath at 60 digits."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(_smooth_uniform_noise_at_60_digits(mpmath.mpf(x)))

    # --- act / assert -----------------
    assert smooth_uniform_noise(x) == pytest.approx(expected, rel=1e-14, abs=1e-15)


@pytest.mark.parametrize("integer", [-1074.0, -3.0, -1.0, 0.0, -0.0, 1.0, 7.0, 2.0**60])
def test_smooth_uniform_noise_is_the_centered_uniform_noise_at_an_integer(integer):
    """At an integer, `smooth_uniform_noise` is `centered_uniform_noise` of that integer, with -0.0 taken as 0.0."""
    assert smooth_uniform_noise(integer) == centered_uniform_noise(integer + 0.0)


@pytest.mark.parametrize("lower_integer", [-40.0, -2.0, -1.0, 0.0, 5.0])
def test_smooth_uniform_noise_runs_monotonically_and_flat_at_its_ends_between_2_integers(lower_integer):
    """Between 2 integers, `smooth_uniform_noise` runs monotonically from 1 noise value to the next, flat at both."""
    # --- arrange ----------------------
    lower_value = centered_uniform_noise(lower_integer)
    upper_value = centered_uniform_noise(lower_integer + 1.0)
    direction = math.copysign(1.0, upper_value - lower_value)

    # --- act --------------------------
    values = [smooth_uniform_noise(lower_integer + k / 64) for k in range(65)]
    steps = [direction * (after - before) for before, after in itertools.pairwise(values)]
    changes_next_to_the_ends = [
        abs(smooth_uniform_noise(lower_integer + 1e-4) - lower_value),
        abs(smooth_uniform_noise(lower_integer + 1.0 - 1e-4) - upper_value),
    ]

    # --- assert -----------------------
    assert values[0] == lower_value
    assert values[-1] == upper_value
    assert all(step > 0.0 for step in steps)
    # a slope of 0 leaves a change of at most 3*(y_upper - y_lower)*t^2, and 2 noise values differ by less than 2
    assert max(changes_next_to_the_ends) < 6e-8


@pytest.mark.parametrize("frequency", [0.3, 1.0, 7.0, 1000.0])
@pytest.mark.parametrize("x", [-1.0, -0.73, -1e-3, 1e-300, 1e-9, 0.2, 0.9, 1.0, 37.5])
def test_log_scale_smooth_noise_agrees_with_mpmath(x, frequency):
    """`log_scale_smooth_noise` is the smooth uniform noise of ``frequency*log2(abs(x))``, by mpmath at 60 digits."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        argument = mpmath.mpf(frequency) * mpmath.log(abs(mpmath.mpf(x)), 2)
        expected = float(_smooth_uniform_noise_at_60_digits(argument))

    # --- act / assert -----------------
    # the argument reaches 10^6 here, so 1 ulp of another platform's log2 moves the noise by up to about 1e-9
    assert log_scale_smooth_noise(x, frequency) == pytest.approx(expected, abs=1e-8)


@pytest.mark.parametrize("frequency", [0.1, 1.0, 100.0, HIGHEST_LOG_SCALE_SMOOTH_NOISE_FREQUENCY])
def test_log_scale_smooth_noise_is_0_at_0_and_the_same_on_both_sides(frequency):
    """`log_scale_smooth_noise` is 0 at ``x = 0``, the same at x and -x, and the noise value of 0 at ``x = 1``."""
    assert log_scale_smooth_noise(0.0, frequency) == 0.0
    assert log_scale_smooth_noise(-0.0, frequency) == 0.0
    assert log_scale_smooth_noise(-0.37, frequency) == log_scale_smooth_noise(0.37, frequency)
    assert log_scale_smooth_noise(1.0, frequency) == centered_uniform_noise(0.0)


@pytest.mark.parametrize("x", [0.0, -0.0, 1.5, -3.3e-200, 1.5 * 2.0**512, 1.7976931348623157e308, 5e-324, -2.2e-308])
def test_float_bits_are_the_ieee_754_bits(x):
    """`_float_bits` gives the IEEE 754 bits of x, for zeros, normal and subnormal values of either sign."""
    assert int(noise._float_bits(x)) == struct.unpack("<Q", struct.pack("<d", x))[0]


def test_the_package_re_exports_every_function_of_its_subpackages():
    """The package's `__all__` holds every name in the `__all__` of each of its subpackages."""
    # --- arrange ----------------------
    subpackages = (elementary_functions, special_functions, distributions, finance)

    # --- act --------------------------
    names_of_subpackages = {name for subpackage in subpackages for name in subpackage.__all__}

    # --- assert -----------------------
    assert names_of_subpackages <= set(math_functions.__all__)
