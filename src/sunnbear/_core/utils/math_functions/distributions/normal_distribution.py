"""This module holds the functions of the standard normal distribution: its log-density, the CDF and its logarithm.

The log-density functions take ``p(y) = exp(-y^2/2)``, the density without its normalizing constant ``1/sqrt(2*pi)``.
The CDF functions are the CDF itself, its logarithm and that logarithm's derivative, the Mills ratio, and the difference
and log-ratio of 2 CDF values.

``Phi`` is the CDF and ``phi`` the density of the standard normal distribution. Far in the left tail, ``Phi(y)``
underflows long before its logarithm does, so the functions that return a logarithm compute ``Phi(y)`` as
``phi(y)*M(-y)``, with ``M(z) = (1 - Phi(z))/phi(z)`` the Mills ratio, and add the logarithms of the 2 factors.
"""

import math

import numba
import numpy as np

_SQRT_HALF = math.sqrt(0.5)
_SQRT_PI = math.sqrt(math.pi)
_SQRT_HALF_PI = math.sqrt(0.5 * math.pi)
_INV_SQRT_2PI = 1.0 / math.sqrt(2.0 * math.pi)
_LOG_SQRT_2PI = 0.5 * math.log(2.0 * math.pi)

# These are the nodes and weights of the 12-point Gauss-Legendre quadrature on [-1, 1]. The quadrature integrates a
# polynomial of degree up to 23 exactly, so it integrates the normal density to full precision over a range on which the
# density's exponent changes by at most about 1.
_GAUSS_LEGENDRE_NODES, _GAUSS_LEGENDRE_WEIGHTS = np.polynomial.legendre.leggauss(12)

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
def normal_cdf(y: float) -> float:
    """Return the CDF of the standard normal distribution, ``Phi(y) = erfc(-y/sqrt(2))/2``."""
    return 0.5 * math.erfc(-y * _SQRT_HALF)


@numba.njit
def normal_cdf_difference(y: float, dy: float) -> float:
    """Return ``Phi(y + dy) - Phi(y)``, with ``Phi`` the CDF of the standard normal distribution, with full precision.

    The difference is the integral of the normal density ``phi`` over ``[y, y + dy]``; subtracting the 2 values of
    ``Phi`` would cancel their leading digits next to ``dy = 0``. The function computes the difference in 1 of 2 ways:

    - where ``|dy|*(|y| + |dy|) <= 1``, as ``phi(y)`` times the integral of ``exp(-y*t - t^2/2)`` over ``t`` from 0 to
      ``dy``, a Gauss-Legendre quadrature; on that range the exponent ``-y*t - t^2/2`` changes by at most about 1;
    - otherwise, as the difference of 2 values of the tail on the side of ``y``: ``Phi`` for a negative ``y`` and
      ``1 - Phi`` for a positive one. Those 2 values then differ enough that their difference loses only a few bits.

    For ``|y|`` above about 38, ``phi(y)`` underflows to 0, and so does the quadrature.
    """
    if abs(dy) * (abs(y) + abs(dy)) <= 1.0:
        return _INV_SQRT_2PI * math.exp(-0.5 * y * y) * _normal_density_ratio_integral(y, dy)
    elif y >= 0.0:
        return 0.5 * (math.erfc(y * _SQRT_HALF) - math.erfc((y + dy) * _SQRT_HALF))
    else:
        return 0.5 * (math.erfc(-(y + dy) * _SQRT_HALF) - math.erfc(-y * _SQRT_HALF))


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
        return math.log1p(-0.5 * math.erfc(y * _SQRT_HALF))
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
        return _INV_SQRT_2PI * math.exp(-0.5 * y * y) / normal_cdf(y)


@numba.njit
def normal_log_cdf_ratio(y: float, dy: float) -> float:
    """Return ``log(Phi(y + dy)/Phi(y))``, with full precision next to ``dy = 0``.

    The function computes the logarithm in 1 of 3 ways:

    - from ``y = _LOWEST_Y_OF_PLAIN_CDF`` on, as ``log1p`` of `normal_cdf_difference` over ``Phi(y)``, unless that
      argument lies below -1/2: there the 2 values differ by more than a factor 2, and their logarithms are subtracted;
    - below `_LOWEST_Y_OF_PLAIN_CDF`, with ``Phi(y) = phi(y)*M(-y)``, where ``|dy|*(|y| + |dy|) <= 1``: the ratio minus
      1 is the integral of ``exp(-y*t - t^2/2)`` over ``t`` from 0 to ``dy``, computed by the quadrature of
      `normal_cdf_difference`, divided by ``M(-y)``;
    - elsewhere below `_LOWEST_Y_OF_PLAIN_CDF`, as the difference of the 2 logarithms; those differ by about 1 or more.
      Where both arguments lie below `_LOWEST_Y_OF_PLAIN_CDF`, the difference of the logarithms of the 2 values of
      ``phi`` is written exactly, as ``-dy*(2*y + dy)/2``.
    """
    if y >= _LOWEST_Y_OF_PLAIN_CDF:
        relative_change = normal_cdf_difference(y, dy) / normal_cdf(y)
        if relative_change > -0.5:
            return math.log1p(relative_change)
        else:
            return normal_log_cdf(y + dy) - normal_log_cdf(y)
    elif abs(dy) * (abs(y) + abs(dy)) <= 1.0:
        return math.log1p(_normal_density_ratio_integral(y, dy) / normal_mills_ratio(-y))
    elif y + dy < _LOWEST_Y_OF_PLAIN_CDF:
        return -0.5 * dy * (2.0 * y + dy) + math.log(normal_mills_ratio(-(y + dy)) / normal_mills_ratio(-y))
    else:
        return normal_log_cdf(y + dy) - normal_log_cdf(y)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _normal_density_ratio_integral(y: float, dy: float) -> float:
    """Return the integral of ``exp(-y*t - t^2/2)`` over ``t`` from 0 to ``dy``, by Gauss-Legendre quadrature.

    The integrand is ``phi(y + t)/phi(y)``; the quadrature keeps full precision where its exponent changes by at most
    about 1, that is where ``|dy|*(|y| + |dy|) <= 1``.
    """
    total = 0.0
    for i in range(len(_GAUSS_LEGENDRE_NODES)):
        t = 0.5 * dy * (1.0 + _GAUSS_LEGENDRE_NODES[i])
        total += _GAUSS_LEGENDRE_WEIGHTS[i] * math.exp(-y * t - 0.5 * t * t)
    return 0.5 * dy * total
