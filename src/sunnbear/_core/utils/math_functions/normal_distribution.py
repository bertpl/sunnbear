"""This module holds the CDF of the standard normal distribution, and the difference of 2 of its values."""

import math

import numba
import numpy as np

_SQRT_HALF = math.sqrt(0.5)
_INV_SQRT_2PI = 1.0 / math.sqrt(2.0 * math.pi)

# The nodes and weights of the 12-point Gauss-Legendre quadrature on [-1, 1]. It integrates a polynomial of degree up to
# 23 exactly, so it integrates the normal density to full precision over a range on which the density's exponent
# changes by at most about 1.
_GAUSS_LEGENDRE_NODES, _GAUSS_LEGENDRE_WEIGHTS = (
    tuple(float(value) for value in array) for array in np.polynomial.legendre.leggauss(12)
)


@numba.njit
def normal_cdf(y: float) -> float:
    """Return the CDF of the standard normal distribution, ``Phi(y) = erfc(-y/sqrt(2))/2``."""
    return 0.5 * math.erfc(-y * _SQRT_HALF)


@numba.njit
def normal_cdf_difference(y: float, dy: float) -> float:
    """Return ``Phi(y + dy) - Phi(y)``, with ``Phi`` the CDF of the standard normal distribution, with full precision.

    The difference is the integral of the normal density ``phi`` over ``[y, y + dy]``; subtracting the 2 values of
    ``Phi`` would cancel their leading digits next to ``dy = 0``. The function computes it in 1 of 2 ways:

    - where ``|dy|*(|y| + |dy|) <= 1``, as a Gauss-Legendre quadrature of
      ``phi(y + t) = phi(y)*exp(-y*t - t^2/2)`` over ``t`` from 0 to ``dy``, whose exponent then changes by at most
      about 1;
    - otherwise, as a difference of the 2 values of the tail on the side of ``y``, ``Phi`` for a negative ``y`` and
      ``1 - Phi`` for a positive one, which then differ enough that their difference loses only a few bits.

    For ``|y|`` above about 38, ``phi(y)`` underflows to 0, and so does the quadrature.
    """
    if abs(dy) * (abs(y) + abs(dy)) <= 1.0:
        total = 0.0
        for i in range(len(_GAUSS_LEGENDRE_NODES)):
            t = 0.5 * dy * (1.0 + _GAUSS_LEGENDRE_NODES[i])
            total += _GAUSS_LEGENDRE_WEIGHTS[i] * math.exp(-y * t - 0.5 * t * t)
        return _INV_SQRT_2PI * math.exp(-0.5 * y * y) * 0.5 * dy * total
    elif y >= 0.0:
        return 0.5 * (math.erfc(y * _SQRT_HALF) - math.erfc((y + dy) * _SQRT_HALF))
    else:
        return 0.5 * (math.erfc(-(y + dy) * _SQRT_HALF) - math.erfc(-y * _SQRT_HALF))
