"""This module holds the weighted Mills ratio, an integral over the upper tail of the standard normal density.

The weighted Mills ratio of a weight ``g`` at ``z >= 0`` is the integral of ``exp(-z*s - s^2/2)*g(s)`` over ``s`` from 0
to infinity, which equals ``exp(z^2/2)`` times the integral of ``exp(-t^2/2)*g(t - z)`` over ``t`` from ``z`` to
infinity.

With ``g = 1`` it is the Mills ratio ``M(z) = (1 - Phi(z))/phi(z)``, with ``Phi`` and ``phi`` the CDF and the density of
the standard normal distribution.

A CDF that is such an integral with a positive weight keeps full precision where its closed form subtracts 2 nearly
equal values.

`weighted_mills_ratio` integrates in 1 of 2 ways:

- from ``z = _LOWEST_Z_OF_LAGUERRE_QUADRATURE`` on, by Gauss-Laguerre quadrature in the variable ``w = z*s + s^2/2``, in
  which the integrand is ``exp(-w)`` times ``g(s)/(z + s)``;
- below it, by Gauss-Legendre quadrature from ``s = 0`` to the ``s`` at which ``z + s`` reaches
  `_LOWEST_Z_OF_LAGUERRE_QUADRATURE`, and from there by Gauss-Laguerre quadrature.

As a function of ``w``, ``g(s)/(z + s)`` has a branch point at ``w = -z^2/2``. The Gauss-Laguerre quadrature keeps full
precision where that point lies at least about 4 from ``w = 0``, and loses precision fast as it nears 0.
`_LOWEST_Z_OF_LAGUERRE_QUADRATURE` is the lowest ``z`` that keeps the branch point that far from ``w = 0``.
"""

import math
from collections.abc import Callable

import numba
import numpy as np

_LOWEST_Z_OF_LAGUERRE_QUADRATURE = 3.0
_N_LAGUERRE_NODES = 24
_N_LEGENDRE_NODES = 16
_LAGUERRE_NODES, _LAGUERRE_WEIGHTS = np.polynomial.laguerre.laggauss(_N_LAGUERRE_NODES)
_LEGENDRE_NODES, _LEGENDRE_WEIGHTS = np.polynomial.legendre.leggauss(_N_LEGENDRE_NODES)


@numba.njit
def weighted_mills_ratio(weight: Callable, z: float, params: tuple) -> float:
    """Return the integral of ``exp(-z*s - s^2/2)*weight(s, *params)`` over ``s`` from 0 to infinity, for ``z >= 0``.

    `weight` must be compiled with `numba.njit`, smooth on ``s >= 0``, and grow at most like a power of ``s``; it takes
    ``s``, the offset from `z`, then `params`.
    """
    if z >= _LOWEST_Z_OF_LAGUERRE_QUADRATURE:
        return _laguerre_quadrature(weight, z, 0.0, params)
    else:
        # Integrate by Gauss-Legendre quadrature over s from 0 to s_end, at which z + s reaches the Gauss-Laguerre
        # quadrature's z
        s_end = _LOWEST_Z_OF_LAGUERRE_QUADRATURE - z
        half_width = 0.5 * s_end
        total = 0.0
        for i in range(_N_LEGENDRE_NODES):
            s = half_width * (1.0 + _LEGENDRE_NODES[i])
            total += _LEGENDRE_WEIGHTS[i] * math.exp(-s * (z + 0.5 * s)) * weight(s, *params)
        # beyond s_end, exp(-z*s - s^2/2) is exp(-s_end*(z + z_end)/2) times the same factor at z_end and s - s_end,
        # with z_end = z + s_end = _LOWEST_Z_OF_LAGUERRE_QUADRATURE
        factor_at_s_end = math.exp(-half_width * (z + _LOWEST_Z_OF_LAGUERRE_QUADRATURE))
        rest = _laguerre_quadrature(weight, _LOWEST_Z_OF_LAGUERRE_QUADRATURE, s_end, params)
        return half_width * total + factor_at_s_end * rest


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _laguerre_quadrature(weight: Callable, z: float, s_start: float, params: tuple) -> float:
    """Return the integral of ``exp(-z*s - s^2/2)*weight(s_start + s, *params)`` over ``s`` from 0 to infinity.

    The quadrature runs over ``w = z*s + s^2/2``, so that ``s = 2*w/(sqrt(z^2 + 2*w) + z)``, which keeps full precision
    next to ``w = 0``, and ``ds = dw/sqrt(z^2 + 2*w)``.
    """
    total = 0.0
    for i in range(_N_LAGUERRE_NODES):
        w = _LAGUERRE_NODES[i]
        root = math.sqrt(z * z + 2.0 * w)
        s = 2.0 * w / (root + z)
        total += _LAGUERRE_WEIGHTS[i] * weight(s_start + s, *params) / root
    return total
