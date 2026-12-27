"""This module holds the log-density functions, the CDF and the CDF difference of the von Mises distribution.

The distribution has the density ``exp(kappa*cos(x))/(2*pi*I_0(kappa))`` on ``[-pi, pi]``, with mean 0, a
concentration ``kappa >= 0`` and ``I_0`` the modified Bessel function of order 0. Its CDF has no closed form.

The log-density functions use ``p(y) = exp(kappa*(cos(y) - 1))``, the density scaled so that its value at its mode 0
is 1. ``cos(y) - 1`` is written as ``-2*sin(y/2)^2``, and the difference of 2 values of ``cos`` as a product of sines,
which keep full precision next to the mode and next to ``y = r``.

The normalized density is ``p(y)`` divided by
``2*pi*exp(-kappa)*I_0(kappa)``; the scaled Bessel function `bessel_i0_scaled`, ``exp(-kappa)*I_0(kappa)``, stays finite
at any ``kappa``.

The CDF functions compute the CDF by Gauss-Legendre quadrature of the density, because every term of a quadrature is
positive, so the result keeps its relative precision far in a tail; the usual series for this CDF loses that precision
there, because its terms cancel.

The density is symmetric, so the lower half ``x <= 0`` gives both tails: the CDF at ``x > 0`` is 1 minus the CDF at
``-x``, and the complement at ``x`` is the CDF at ``-x``.

The relative error is a few times 1e-16 next to the mode. In a tail it is about 1e-16 times the density's exponent
``2*kappa*sin(x/2)^2``, because the rounding error of that exponent carries over to the value: about 7e-14 at an
exponent of 600.
"""

import math

import numba
import numpy as np

from sunnbear._core.utils.math_functions.special_functions import bessel_i0_scaled

from .cdf_difference import SupportType, make_cdf_difference

# The integration splits its range into intervals of equal width, called panels, and applies to each panel the
# Gauss-Legendre quadrature on [-1, 1] with these nodes and weights.
_GAUSS_LEGENDRE_NODES, _GAUSS_LEGENDRE_WEIGHTS = np.polynomial.legendre.leggauss(20)

# The panel width is set so that the density's exponent changes by about this much over the first panel below x.
_EXPONENT_CHANGE_PER_PANEL = 1.5
# The quadrature stops at the panel below which the density is less than this fraction of its value at x.
_NEGLIGIBLE_DENSITY_RATIO = 1e-19
# This is pi minus `math.pi`, the rounding error of pi in float64.
_PI_ROUNDING_ERROR = 1.2246467991473532e-16
_LOG_2PI = math.log(2.0 * math.pi)


# ==================================================================================================
#  Log-density
# ==================================================================================================
@numba.njit
def von_mises_log_density(y: float, kappa: float) -> float:
    """Return ``log p(y) = kappa*(cos(y) - 1)``, computed as ``-2*kappa*sin(y/2)^2``."""
    return -2.0 * kappa * math.sin(0.5 * y) ** 2


@numba.njit
def von_mises_log_density_ratio(offset: float, r: float, kappa: float) -> float:
    """Return ``log p(r + offset) - log p(r) = -2*kappa*sin(offset/2)*sin(r + offset/2)``, precise next to ``r``.

    The product comes from ``cos(r + offset) - cos(r) = -2*sin(offset/2)*sin(r + offset/2)``.
    """
    return -2.0 * kappa * math.sin(0.5 * offset) * math.sin(r + 0.5 * offset)


@numba.njit
def von_mises_log_density_derivative(y: float, kappa: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-kappa*sin(y)``."""
    return -kappa * math.sin(y)


@numba.njit
def von_mises_log_normalized_density(y: float, kappa: float) -> float:
    """Return the log of the normalized density, ``log p(y) - log(2*pi*exp(-kappa)*I_0(kappa))``, for ``|y| <= pi``.

    It is finite also where the density itself underflows to 0.
    """
    return von_mises_log_density(y, kappa) - _LOG_2PI - math.log(bessel_i0_scaled(kappa))


@numba.njit
def von_mises_density(y: float, kappa: float) -> float:
    """Return the normalized density at ``-pi <= y <= pi``."""
    return math.exp(von_mises_log_normalized_density(y, kappa))


# ==================================================================================================
#  CDF, complement and difference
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
        return _cdf_at_or_below_mode(x, kappa)
    else:
        return 1.0 - _cdf_at_or_below_mode(-x, kappa)


@numba.njit
def von_mises_cdf_complement(x: float, kappa: float) -> float:
    """Return 1 minus the CDF at ``x`` of the von Mises distribution with mean 0 and concentration ``kappa >= 0``.

    Where the complement is small, the function computes the complement without subtracting the CDF from 1, so that
    the complement keeps its relative precision. The function returns NaN where `von_mises_cdf` does.
    """
    return von_mises_cdf(-x, kappa)


# `_cdf_difference_between_split_points(offset, r, kappa)` returns ``F(r + offset) - F(r)`` as the module
# `cdf_difference` describes, but only where ``r`` and ``r + offset`` lie on 1 stretch between the split points
# `_SPLIT_POINTS`.
#
# The metric ``M`` of the module `cdf_difference` bounds the change of the density's exponent only where the
# derivative's magnitude is monotone over the interval.
_cdf_difference_between_split_points = make_cdf_difference(
    support_type=SupportType.WHOLE_LINE,
    log_density_ratio=von_mises_log_density_ratio,
    log_density_derivative=von_mises_log_density_derivative,
    density=von_mises_density,
    cdf=von_mises_cdf,
    cdf_complement=von_mises_cdf_complement,
)

# The derivative of the log-density, ``-kappa*sin(y)``, has a monotone magnitude between each 2 neighbors of these
# positions and the support's ends.
_SPLIT_POINTS = (-0.5 * math.pi, 0.0, 0.5 * math.pi)


@numba.njit
def von_mises_cdf_difference(offset: float, r: float, kappa: float) -> float:
    """Return ``F(r + offset) - F(r)`` for ``-pi < r < pi``, with full precision also next to ``offset = 0``.

    Past a support end, ``F`` is 0 or 1. Inside the support, the function splits the interval from ``r`` to ``r +
    offset`` at each of `_SPLIT_POINTS` inside it, and adds the CDF differences over the pieces, which all have the sign
    of ``offset``.

    Over each piece, the difference comes from the module `cdf_difference`. Next to the piece's start, that module
    integrates the density, which repeats periodically past ``-pi`` and ``pi``; the function therefore treats a
    ``r + offset`` past an end of the support on its own.
    """
    y = r + offset
    if y <= -math.pi:
        return -von_mises_cdf(r, kappa)
    elif y >= math.pi:
        return von_mises_cdf_complement(r, kappa)
    else:
        total = 0.0
        start = r
        for i in range(len(_SPLIT_POINTS)):
            # the split points are visited from r toward y
            split_point = _SPLIT_POINTS[i] if offset > 0.0 else _SPLIT_POINTS[len(_SPLIT_POINTS) - 1 - i]
            if min(start, y) < split_point < max(start, y):
                total += _cdf_difference_between_split_points(split_point - start, start, kappa)
                start = split_point
        if start == r:
            return _cdf_difference_between_split_points(offset, r, kappa)
        else:
            return total + _cdf_difference_between_split_points(y - start, start, kappa)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _cdf_at_or_below_mode(x: float, kappa: float) -> float:
    """Return the CDF at ``x <= 0``, from the density at ``x`` and an integral of ratios of the density.

    The integral of the density from ``-pi`` to ``x`` is the density at ``x`` times the integral of the density's ratio
    to its value at ``x``. With ``p`` scaled to 1 at the mode, the CDF is that product divided by
    ``2*pi*exp(-kappa)*I_0(kappa)``. ``p(x)`` is tiny in a tail, so the function multiplies by it last.
    """
    # x + math.pi is exact next to -pi, so that adding the rounding error of pi gives the distance to the support's end
    distance_to_lower_end = (x + math.pi) + _PI_ROUNDING_ERROR
    if distance_to_lower_end <= 0.0:
        return 0.0
    else:
        sin_half_x = math.sin(0.5 * x)
        density_ratio_to_mode = math.exp(-2.0 * kappa * sin_half_x * sin_half_x)
        ratio_integral_below_x = _density_ratio_integral(x, distance_to_lower_end, kappa)
        return density_ratio_to_mode * (ratio_integral_below_x / (2.0 * math.pi * bessel_i0_scaled(kappa)))


@numba.njit
def _density_ratio_integral(x: float, distance_to_lower_end: float, kappa: float) -> float:
    """Return the integral over ``t`` from ``-pi`` to ``x <= 0`` of ``exp(kappa*(cos(t) - cos(x)))``.

    The integrand is the density at ``t`` over the density at ``x``: 1 at ``x``, and falling toward ``-pi``.

    The function integrates over the distance ``distance_below_x = x - t`` below ``x``, in panels of equal width from
    ``distance_below_x = 0`` up, and stops at the support's end or where the integrand has become negligible.

    The panel width follows from the rate at which the exponent falls just below ``x``: ``kappa*|sin(x)|``, or
    ``sqrt(kappa)`` next to the mode, where the density is close to a normal density with standard deviation
    ``1/sqrt(kappa)``.

    ``distance_to_lower_end`` is ``x + pi``; the caller computes it with the rounding error of `math.pi` added, so that
    it stays exact next to ``-pi``.
    """
    panel_width = _EXPONENT_CHANGE_PER_PANEL / max(math.sqrt(kappa), kappa * abs(math.sin(x)), 1.0)
    total = 0.0
    panel_min_distance_below_x = 0.0
    while True:
        panel_max_distance_below_x = min(panel_min_distance_below_x + panel_width, distance_to_lower_end)
        half_width = 0.5 * (panel_max_distance_below_x - panel_min_distance_below_x)
        panel_sum = 0.0
        for i in range(len(_GAUSS_LEGENDRE_NODES)):
            distance_below_x = panel_min_distance_below_x + half_width * (1.0 + _GAUSS_LEGENDRE_NODES[i])
            panel_sum += _GAUSS_LEGENDRE_WEIGHTS[i] * _density_ratio(x, distance_below_x, kappa)
        total += half_width * panel_sum
        panel_min_distance_below_x = panel_max_distance_below_x
        if (
            panel_min_distance_below_x >= distance_to_lower_end
            or _density_ratio(x, panel_min_distance_below_x, kappa) < _NEGLIGIBLE_DENSITY_RATIO
        ):
            break
    return total


@numba.njit
def _density_ratio(x: float, distance_below_x: float, kappa: float) -> float:
    """Return the density at ``x - distance_below_x`` over the density at ``x``, an exponential of 2 cosines.

    The difference of the 2 cosines is written as a product of 2 sines, which does not cancel for a small
    ``distance_below_x``.
    """
    return math.exp(-2.0 * kappa * math.sin(x - 0.5 * distance_below_x) * math.sin(-0.5 * distance_below_x))
