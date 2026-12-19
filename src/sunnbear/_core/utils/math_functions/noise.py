"""The noise functions return values that depend only on x: the same x always gives the same value.

A formula is a pure function of x, c and its parameters, so a published function with random noise takes its noise
from x itself.

The functions of the section "Noise" mix the 64 bits of x with splitmix64's finalizer (Sebastiano Vigna,
https://prng.di.unimi.it/splitmix64.c), whose output bits each depend on every input bit, so neighboring x-values get
unrelated noise, distributed like independent random draws.

The functions of the section "Smooth noise" take such noise values only at the integers and join them by a smooth
curve, so neighboring x-values get nearly the same value.
"""

import math
import re
import warnings

import numba
import numpy as np
from numpy import uint64

# With numba's JIT disabled, the mixing runs as numpy scalar arithmetic, which warns on every uint64 overflow;
# splitmix64 relies on that overflow wrapping around modulo 2^64, so the warning reports no error.
warnings.filterwarnings(
    "ignore",
    message=r"overflow encountered in scalar (add|multiply|left_shift)",
    category=RuntimeWarning,
    module=re.escape(__name__) + r"\Z",
)

# _UNIT_SCALE maps the top 53 bits of a mixed integer to a float in [0, 1), each value a multiple of 2^-53
_UNIT_SCALE = 2.0**-53

# Up to this frequency, float64 rounds the argument ``frequency*log2(abs(x))`` that `log_scale_smooth_noise` passes to
# `smooth_uniform_noise` by less than 1/1000 of the distance between 2 consecutive integers, at every float x:
# ``abs(log2(abs(x)))`` is at most 1074, so the rounding of the logarithm and of the product stays below
# ``3e-13*frequency``.
HIGHEST_LOG_SCALE_SMOOTH_NOISE_FREQUENCY = 1e9


# ==================================================================================================
#  Noise
# ==================================================================================================
@numba.njit
def uniform_noise(x: float) -> float:
    """Return a value in [0, 1) that depends only on x, distributed as a uniform random draw; NaN for a non-finite x."""
    if not math.isfinite(x):
        return math.nan
    else:
        return _unit_value(_splitmix64(_float_bits(x)))


@numba.njit
def centered_uniform_noise(x: float) -> float:
    """Return ``2*uniform_noise(x) - 1``, a value in [-1, 1) that depends only on x; NaN for a non-finite x."""
    return 2.0 * uniform_noise(x) - 1.0


@numba.njit
def normal_noise(x: float) -> float:
    """Return a value that depends only on x, distributed as a standard normal random draw; NaN for a non-finite x."""
    if not math.isfinite(x):
        return math.nan
    else:
        mixed_integer = _splitmix64(_float_bits(x))
        radius_unit_value = 1.0 - _unit_value(mixed_integer)  # in (0, 1], so that its log is finite
        angle_unit_value = _unit_value(_splitmix64(mixed_integer))
        # the Box-Muller transform turns the 2 uniform values into 1 standard normal value
        return math.sqrt(-2.0 * math.log(radius_unit_value)) * math.cos(2.0 * math.pi * angle_unit_value)


# ==================================================================================================
#  Smooth noise
# ==================================================================================================
@numba.njit
def smooth_uniform_noise(x: float) -> float:
    """Return the noise values of the integers, joined by cubics with slope 0 at each integer; NaN for a non-finite x.

    At an integer ``i``, the value is ``y_i = centered_uniform_noise(i)``. Between ``i`` and ``i + 1``, with
    ``t = x - i``, the value is ``y_i + (y_(i+1) - y_i)*(3*t^2 - 2*t^3)``, which runs monotonically from 1 noise value
    to the next. So:

    - the values stay within [-1, 1];
    - the slope is continuous;
    - each piece between 2 integers depends only on the noise values at its 2 ends.
    """
    if not math.isfinite(x):
        return math.nan
    else:
        # floor returns -0.0 for x = -0.0, whose noise value differs from that of 0.0; adding 0.0 turns -0.0 into 0.0
        lower_integer = np.floor(x) + 0.0
        t = x - lower_integer
        lower_value = centered_uniform_noise(lower_integer)
        upper_value = centered_uniform_noise(lower_integer + 1.0)
        return lower_value + (upper_value - lower_value) * t * t * (3.0 - 2.0 * t)


@numba.njit
def log_scale_smooth_noise(x: float, frequency: float) -> float:
    """Return ``smooth_uniform_noise(frequency*log2(abs(x)))``, and 0 at ``x = 0``; NaN for a non-finite x.

    `frequency` is the number of new noise values each time ``abs(x)`` halves, so the noise looks alike at every scale
    of x. The noise depends only on ``abs(x)``, so it is the same on both sides of ``x = 0``. The logarithm is
    undefined at ``x = 0``, where the value is 0, the middle of the noise's range.

    A caller keeps `frequency` at or below `HIGHEST_LOG_SCALE_SMOOTH_NOISE_FREQUENCY`, above which float64 rounds the
    argument of `smooth_uniform_noise` too coarsely.
    """
    if x == 0.0:
        return 0.0
    else:
        return smooth_uniform_noise(frequency * math.log2(abs(x)))


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _float_bits(x: float) -> uint64:
    """Return the 64 bits of a finite float64 x, as IEEE 754 lays them out: sign, 11 exponent bits, 52 mantissa bits.

    The bits are computed from `math.frexp`, because numba cannot compile a view of a scalar float's memory as an
    integer.
    """
    # frexp gives |x| = m*2^e with 0.5 <= m < 1
    mantissa, exponent = math.frexp(abs(x))
    if x == 0.0:
        exponent_field, mantissa_field = 0, 0
    elif exponent > -1022:
        # a normal x stores e + 1022 as its exponent field, and the 52 bits after the leading 1 of m
        exponent_field, mantissa_field = exponent + 1022, int(math.ldexp(mantissa, 53)) - 2**52
    else:
        # a subnormal x stores 0 as its exponent field, and |x|*2^1074 as its mantissa field
        exponent_field, mantissa_field = 0, int(math.ldexp(abs(x), 1074))
    sign_field = 1 if math.copysign(1.0, x) < 0.0 else 0
    return (uint64(sign_field) << uint64(63)) | (uint64(exponent_field) << uint64(52)) | uint64(mantissa_field)


@numba.njit
def _splitmix64(z: uint64) -> uint64:
    """Return splitmix64's next output for the state `z`.

    The output is `z` plus splitmix64's increment, with its bits then mixed by 3 xor-shifts and 2 multiplications.
    """
    z = z + uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> uint64(30))) * uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> uint64(27))) * uint64(0x94D049BB133111EB)
    return z ^ (z >> uint64(31))


@numba.njit
def _unit_value(z: uint64) -> float:
    """Return the top 53 bits of `z` as a float in [0, 1)."""
    return float(z >> uint64(11)) * _UNIT_SCALE
