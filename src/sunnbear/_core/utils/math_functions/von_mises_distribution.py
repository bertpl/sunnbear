"""This module holds the CDF of the von Mises distribution and its complement.

The distribution has the density ``exp(kappa*cos(x))/(2*pi*I_0(kappa))`` on ``[-pi, pi]``, with mean 0, a
concentration ``kappa >= 0`` and ``I_0`` the modified Bessel function of order 0. Its CDF has no closed form. The
functions compute it by Gauss-Legendre quadrature of the density, because every term of a quadrature is positive, so
the result keeps its relative precision far in a tail; the usual series for this CDF ends with a sum that cancels there.

The density is symmetric, so the lower half ``x <= 0`` gives both tails: the CDF at ``x > 0`` is 1 minus the CDF at
``-x``, and the complement at ``x`` is the CDF at ``-x``. The same quadrature over the whole lower half gives half of
the density's integral, so the functions need no Bessel function.
"""

import math

import numba
import numpy as np

# These are the nodes and weights of the Gauss-Legendre quadrature on [-1, 1] that every panel uses.
_GAUSS_LEGENDRE_NODES, _GAUSS_LEGENDRE_WEIGHTS = np.polynomial.legendre.leggauss(20)

# A panel is so wide that the density's exponent changes by about this much over the first panel below x.
_EXPONENT_CHANGE_PER_PANEL = 1.5
# The quadrature stops at the panel below which the density is less than this fraction of its value at x.
_NEGLIGIBLE_DENSITY_RATIO = 1e-19
# This is pi minus `math.pi`, the rounding error of pi in float64.
_PI_ROUNDING_ERROR = 1.2246467991473532e-16


# ==================================================================================================
#  CDF and complement
# ==================================================================================================
@numba.njit
def von_mises_cdf(x: float, kappa: float) -> float:
    """Return the CDF at ``x`` of the von Mises distribution with mean 0 and concentration ``kappa >= 0``.

    The CDF is 0 for ``x`` at or below ``-pi`` and 1 at or above ``pi``: the function does not continue the
    distribution periodically. It returns NaN for a NaN ``x``, and for a ``kappa`` that is negative, infinite or NaN.
    """
    if math.isnan(x) or not (0.0 <= kappa < math.inf):
        return math.nan
    elif x <= 0.0:
        return _cdf_of_lower_half(x, kappa)
    else:
        return 1.0 - _cdf_of_lower_half(-x, kappa)


@numba.njit
def von_mises_cdf_complement(x: float, kappa: float) -> float:
    """Return 1 minus the CDF at ``x`` of the von Mises distribution with mean 0 and concentration ``kappa >= 0``.

    Where the complement is small, the function computes it without subtracting the CDF from 1, so that it keeps its
    relative precision. It returns NaN where `von_mises_cdf` does.
    """
    return von_mises_cdf(-x, kappa)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _cdf_of_lower_half(x: float, kappa: float) -> float:
    """Return the CDF at ``x <= 0``, as the density at ``x`` times the ratio of 2 integrals of density ratios.

    The integral of the density from ``-pi`` to ``x`` is the density at ``x`` times the integral of the density's ratio
    to that value. The density at ``x`` is far smaller than that integral's terms in a tail, so the function multiplies
    by it last, and in the form ``exp(-2*kappa*sin(x/2)^2)``, its ratio to the density at the mode.
    """
    # x + math.pi is exact next to -pi, so that adding the rounding error of pi gives the distance to the support's end
    distance_to_lower_end = (x + math.pi) + _PI_ROUNDING_ERROR
    if distance_to_lower_end <= 0.0:
        return 0.0
    else:
        sin_half_x = math.sin(0.5 * x)
        density_ratio_to_mode = math.exp(-2.0 * kappa * sin_half_x * sin_half_x)
        integral_below_x = _density_ratio_integral(x, distance_to_lower_end, kappa)
        integral_of_lower_half = _density_ratio_integral(0.0, math.pi, kappa)
        return density_ratio_to_mode * integral_below_x / (2.0 * integral_of_lower_half)


@numba.njit
def _density_ratio_integral(x: float, distance_to_lower_end: float, kappa: float) -> float:
    """Return the integral over ``t`` from ``-pi`` to ``x <= 0`` of ``exp(kappa*(cos(t) - cos(x)))``.

    The integrand is the density at ``t`` over the density at ``x``: 1 at ``x``, and falling toward ``-pi``. The
    function integrates over the distance ``u = x - t`` below ``x``, in panels of equal width from ``u = 0`` up, and
    stops at the support's end or where the integrand has become negligible. The panel width follows from the rate at
    which the exponent falls just below ``x``: ``kappa*|sin(x)|``, or ``sqrt(kappa)`` next to the mode, where the
    density is a bell curve of that inverse width.
    """
    panel_width = _EXPONENT_CHANGE_PER_PANEL / max(math.sqrt(kappa), kappa * abs(math.sin(x)), 1.0)
    total = 0.0
    u_lower = 0.0
    while True:
        u_upper = min(u_lower + panel_width, distance_to_lower_end)
        half_width = 0.5 * (u_upper - u_lower)
        panel_sum = 0.0
        for i in range(len(_GAUSS_LEGENDRE_NODES)):
            u = u_lower + half_width * (1.0 + _GAUSS_LEGENDRE_NODES[i])
            panel_sum += _GAUSS_LEGENDRE_WEIGHTS[i] * _density_ratio(x, u, kappa)
        total += half_width * panel_sum
        u_lower = u_upper
        if u_lower >= distance_to_lower_end or _density_ratio(x, u_lower, kappa) < _NEGLIGIBLE_DENSITY_RATIO:
            break
    return total


@numba.njit
def _density_ratio(x: float, u: float, kappa: float) -> float:
    """Return ``exp(kappa*(cos(x - u) - cos(x)))``, the density at ``x - u`` over the density at ``x``.

    The difference of the 2 cosines is written as a product of 2 sines, which does not cancel for a small ``u``.
    """
    return math.exp(-2.0 * kappa * math.sin(x - 0.5 * u) * math.sin(-0.5 * u))
