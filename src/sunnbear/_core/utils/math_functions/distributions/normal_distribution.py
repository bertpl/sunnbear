"""This module holds the standard normal distribution's density and log-density, its CDF and the CDF's logarithm.

The log-density functions use ``p(y) = exp(-y^2/2)``, the density without its normalizing constant ``1/sqrt(2*pi)``;
`normal_density` is the normalized density, and `normal_log_normalized_density` its logarithm. The CDF functions compute
the CDF, its logarithm, and quantities derived from them, such as the Mills ratio and the difference of 2 CDF values.

``Phi`` is the CDF and ``phi`` the density of the standard normal distribution. Far in the left tail, ``Phi(y)``
underflows long before its logarithm does, so the functions that return a logarithm compute ``Phi(y)`` as
``phi(y)*M(-y)``, with ``M(z) = (1 - Phi(z))/phi(z)`` the Mills ratio, and add the logarithms of the 2 factors.
"""

import math

import numba

from .cdf_difference import (
    SupportType,
    density_ratio_integral,
    is_density_ratio_integral_accurate,
    make_cdf_difference,
)

_SQRT_HALF = math.sqrt(0.5)
_SQRT_PI = math.sqrt(math.pi)
_SQRT_HALF_PI = math.sqrt(0.5 * math.pi)
_INV_SQRT_2PI = 1.0 / math.sqrt(2.0 * math.pi)
_LOG_SQRT_2PI = 0.5 * math.log(2.0 * math.pi)

# Below this y, `normal_log_cdf` and `normal_log_cdf_ratio` compute Phi(y) as phi(y)*M(-y): Phi(-5) is about 3e-7, so
# above it the 2 functions lose no precision to Phi's own rounding.
_LOWEST_Y_OF_PLAIN_CDF = -5.0

# From this w = z/sqrt(2) on, `normal_mills_ratio` evaluates the continued fraction of erfc, because exp(w^2)*erfc(w)
# would underflow in erfc first; the fraction's `_N_CONTINUED_FRACTION_TERMS` terms give full precision from there.
_LOWEST_W_OF_CONTINUED_FRACTION = 4.0
_N_CONTINUED_FRACTION_TERMS = 80


@numba.njit
def normal_log_density(y: float) -> float:
    """Return ``log p(y) = -y^2/2``."""
    return -0.5 * y * y


@numba.njit
def normal_log_density_ratio(u: float, r: float) -> float:
    """Return ``log p(r + u) - log p(r) = -u*(2*r + u)/2``, with full precision next to ``u = 0``."""
    return -0.5 * u * (2.0 * r + u)


@numba.njit
def normal_log_density_derivative(y: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-y``."""
    return -y


@numba.njit
def normal_density(y: float) -> float:
    """Return the density of the standard normal distribution, ``phi(y) = exp(-y^2/2)/sqrt(2*pi)``."""
    return _INV_SQRT_2PI * math.exp(-0.5 * y * y)


@numba.njit
def normal_log_normalized_density(y: float) -> float:
    """Return ``log phi(y) = -y^2/2 - log(sqrt(2*pi))``, also where ``phi(y)`` itself underflows to 0."""
    return -0.5 * y * y - _LOG_SQRT_2PI


@numba.njit
def normal_cdf(y: float) -> float:
    """Return the CDF of the standard normal distribution, ``Phi(y) = erfc(-y/sqrt(2))/2``."""
    return 0.5 * math.erfc(-y * _SQRT_HALF)


@numba.njit
def normal_cdf_complement(y: float) -> float:
    """Return ``1 - Phi(y) = erfc(y/sqrt(2))/2``, with full precision also where it is small."""
    return 0.5 * math.erfc(y * _SQRT_HALF)


# `normal_cdf_difference(u, r)` returns ``Phi(r + u) - Phi(r)`` with full precision, also next to ``u = 0``, as the
# module `cdf_difference` describes. For ``|r|`` above about 38, ``phi(r)`` underflows to 0, and so does the difference
# next to ``u = 0``.
normal_cdf_difference = make_cdf_difference(
    support_type=SupportType.WHOLE_LINE,
    log_density_ratio=normal_log_density_ratio,
    log_density_derivative=normal_log_density_derivative,
    density=normal_density,
    cdf=normal_cdf,
    cdf_complement=normal_cdf_complement,
)


@numba.njit
def normal_mills_ratio(z: float) -> float:
    """Return the Mills ratio ``M(z) = (1 - Phi(z))/phi(z)`` for ``z >= 0``, also where ``1 - Phi(z)`` underflows.

    The ratio is ``sqrt(pi/2)*erfcx(w)`` at ``w = z/sqrt(2)``, with ``erfcx(w) = exp(w^2)*erfc(w)`` the scaled
    complementary error function: next to 0 computed as written, further out by the continued fraction of ``erfc``,
    evaluated backward.
    """
    w = z * _SQRT_HALF
    if w < _LOWEST_W_OF_CONTINUED_FRACTION:
        erfcx = math.exp(w * w) * math.erfc(w)
    else:
        t = w
        for n in range(_N_CONTINUED_FRACTION_TERMS, 0, -1):
            t = w + 0.5 * n / t
        erfcx = 1.0 / (_SQRT_PI * t)
    return _SQRT_HALF_PI * erfcx


@numba.njit
def normal_log_cdf(y: float) -> float:
    """Return ``log Phi(y)``, also far in the left tail, where ``Phi(y)`` itself underflows to 0.

    The function computes the logarithm in 1 of 3 ways:

    - for a positive ``y``, as ``log1p`` of minus the upper tail;
    - from `_LOWEST_Y_OF_PLAIN_CDF` up to 0, as the logarithm of `normal_cdf`;
    - below `_LOWEST_Y_OF_PLAIN_CDF`, from `normal_log_cdf_plus_half_square`, because ``Phi`` itself underflows below
      about -38.
    """
    if y > 0.0:
        return math.log1p(-normal_cdf_complement(y))
    elif y >= _LOWEST_Y_OF_PLAIN_CDF:
        return math.log(normal_cdf(y))
    else:
        return -0.5 * y * y + normal_log_cdf_plus_half_square(y)


@numba.njit
def normal_log_cdf_plus_half_square(y: float) -> float:
    """Return ``log Phi(y) + y^2/2`` for ``y <= 0``, computed as ``log M(-y) - log(sqrt(2*pi))``.

    A caller whose own terms hold ``-y^2/2`` uses it to cancel that term exactly, where ``y^2/2`` and ``log Phi(y)``
    are both large.
    """
    return math.log(normal_mills_ratio(-y)) - _LOG_SQRT_2PI


@numba.njit
def normal_log_cdf_derivative(y: float) -> float:
    """Return the derivative of ``log Phi`` at `y`, ``phi(y)/Phi(y)``, also where ``Phi(y)`` underflows.

    For a negative ``y`` the quotient is ``1/M(-y)``, which keeps full precision far in the left tail.
    """
    if y < 0.0:
        return 1.0 / normal_mills_ratio(-y)
    else:
        return normal_density(y) / normal_cdf(y)


@numba.njit
def normal_log_cdf_ratio(u: float, r: float) -> float:
    """Return ``log(Phi(r + u)/Phi(r))``, with full precision next to ``u = 0``.

    The function computes the logarithm in 1 of 3 ways:

    - from ``r = _LOWEST_Y_OF_PLAIN_CDF`` on, as ``log1p`` of `normal_cdf_difference` over ``Phi(r)``, unless that
      argument lies below -1/2: there the 2 values differ by more than a factor 2, and their logarithms are subtracted;
    - below `_LOWEST_Y_OF_PLAIN_CDF`, with ``Phi(r) = phi(r)*M(-r)``, where `is_density_ratio_integral_accurate` holds:
      the ratio minus 1 is `density_ratio_integral`, the integral of ``phi(r + t)/phi(r)`` over ``t`` from 0 to ``u``,
      divided by ``M(-r)``;
    - elsewhere below `_LOWEST_Y_OF_PLAIN_CDF`, as the difference of the 2 logarithms; those differ by about 1 or more.
      Where both arguments lie below `_LOWEST_Y_OF_PLAIN_CDF`, the difference of the logarithms of the 2 values of
      ``phi`` is written exactly, as ``-u*(2*r + u)/2``.
    """
    if r >= _LOWEST_Y_OF_PLAIN_CDF:
        relative_change = normal_cdf_difference(u, r) / normal_cdf(r)
        if relative_change > -0.5:
            return math.log1p(relative_change)
        else:
            return normal_log_cdf(r + u) - normal_log_cdf(r)
    elif is_density_ratio_integral_accurate(normal_log_density_derivative, u, r, ()):
        return math.log1p(density_ratio_integral(normal_log_density_ratio, u, r, ()) / normal_mills_ratio(-r))
    elif r + u < _LOWEST_Y_OF_PLAIN_CDF:
        return normal_log_density_ratio(u, r) + math.log(normal_mills_ratio(-(r + u)) / normal_mills_ratio(-r))
    else:
        return normal_log_cdf(r + u) - normal_log_cdf(r)
