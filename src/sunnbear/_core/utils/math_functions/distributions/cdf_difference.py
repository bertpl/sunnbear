"""This module builds a distribution's CDF difference ``F(r + offset) - F(r)``, with full precision next to ``r``.

Next to ``offset = 0``, the 2 values of the CDF ``F`` are nearly equal, and subtracting them cancels their leading
digits. `make_cdf_difference` takes a distribution's functions once, at import, and returns a compiled function that
computes the difference in 1 of 2 ways:

- **where subtracting 2 tail values doesn't cancel,** as the difference of the tail values at ``r`` and at
  ``y = r + offset``. The tail is the one on the side of ``r``: ``F`` where ``F(r) <= 1/2``, and ``1 - F`` otherwise.
  `can_subtract_without_cancellation` decides where the subtraction doesn't cancel;
- **elsewhere,** as the density at ``r`` times the integral of the density ratio ``exp(log p(t) - log p(r))`` over ``t``
  from ``r`` to ``y``, by Gauss-Legendre quadrature, if that is accurate. The quadrature evaluates the integrand at
  fixed positions inside the interval, its nodes, and sums the values with fixed weights.

On a support with an end, the integral runs over the logarithm of the distance to the end nearer to ``r``. In that
variable, the integrand stays smooth also next to a pole of the density at that end, such as the gamma density's pole
at 0 for a shape below 1.

The quadrature is accurate where the exponent of its integrand changes little over the interval. The metric ``M``
measures that change: it is the interval's length in the integration variable times the largest absolute derivative of
the exponent at the interval's 2 ends.

``M`` bounds that change only where the derivative's magnitude is monotone over the interval. The CDF difference
integrates only where ``M`` is at most `_LARGEST_METRIC_OF_INTEGRAL`. Where ``M`` is larger, the CDF difference is the
difference of the 2 tail values, which loses few bits to cancellation there.

A small ``M`` doesn't always make the quadrature accurate. The slope of the exponent can change within a short part of
the interval, as it does for an exponentially modified Gaussian with a small ``lambda``.

If the interval is much longer than that short part, the `_N_NODES` nodes can miss the change. Over such an interval,
the tail values usually differ enough to be subtracted.
"""

import math
from collections.abc import Callable
from enum import Enum

import numba
import numpy as np

from sunnbear._core.utils.math_functions.elementary_functions import (
    can_subtract_without_cancellation,
    log_position_ratio,
)

_N_NODES = 16
_GAUSS_LEGENDRE_NODES, _GAUSS_LEGENDRE_WEIGHTS = np.polynomial.legendre.leggauss(_N_NODES)

# The CDF difference integrates only where the metric M of the module docstring is at most this value. Where M bounds
# the change of the exponent, this value lies below the largest M at which the integral with `_N_NODES` nodes keeps full
# precision.
_LARGEST_METRIC_OF_INTEGRAL = 2.0


# ==================================================================================================
#  SupportType
# ==================================================================================================
class SupportType(Enum):
    """A `SupportType` names a distribution's support, which sets the arguments that its functions take for a position.

    A position function of the distribution, such as its density or its CDF, takes the position's arguments, then the
    distribution's parameters:

    - `WHOLE_LINE`: ``y``; the log-density ratio takes ``(offset, r)``;
    - `POSITIVE_HALF_LINE`: ``y``; the log-density ratio takes ``(y, offset, r)``;
    - `UNIT_INTERVAL`: ``(y, distance_to_upper_end)``; the log-density ratio takes
      ``(y, distance_to_upper_end, offset, r)``.

    A CDF difference from `make_cdf_difference` takes the arguments of the log-density ratio.
    """

    WHOLE_LINE = "whole_line"
    POSITIVE_HALF_LINE = "positive_half_line"
    UNIT_INTERVAL = "unit_interval"

    def make_position_function_caller(self) -> Callable:
        """Return a compiled function that calls a position function with the arguments that this support lists.

        The returned function takes the position function, ``y``, ``yc`` and the parameters as a tuple; ``yc`` is the
        distance to the upper end, which only `UNIT_INTERVAL` passes on.
        """
        if self is SupportType.UNIT_INTERVAL:

            @numba.njit
            def call_position_function(function: Callable, y: float, yc: float, params: tuple) -> float:
                return function(y, yc, *params)

        else:

            @numba.njit
            def call_position_function(function: Callable, y: float, yc: float, params: tuple) -> float:
                return function(y, *params)

        return call_position_function


# ==================================================================================================
#  The factory
# ==================================================================================================
def make_cdf_difference(
    *,
    support_type: SupportType,
    log_density_ratio: Callable,
    log_density_derivative: Callable,
    density: Callable,
    cdf: Callable,
    cdf_complement: Callable,
) -> Callable:
    """Return the compiled CDF difference ``F(r + offset) - F(r)`` of 1 distribution, as the module docstring describes.

    The returned function takes the arguments of `log_density_ratio`, then the distribution's parameters, as
    `support_type` describes; ``offset`` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    Each function passed must be compiled with `numba.njit`, because the returned function calls it from compiled code.

    Args:
        support_type: The distribution's support, which sets the arguments of the functions below and of the returned
            function.
        log_density_ratio: ``log p(y) - log p(r)``, with full precision next to ``offset = 0``; ``p`` may lack its
            normalizing constant.
        log_density_derivative: The derivative of ``log p`` at a position. The returned function reads it at ``r`` and
            ``r + offset`` only, so the magnitude of the derivative must be largest at ``r`` or ``r + offset`` for every
            interval from ``r`` to ``r + offset`` that the returned function is called with.
        density: The normalized density at a position.
        cdf: The CDF ``F`` at a position.
        cdf_complement: ``1 - F`` at a position, with full precision where it is small.
    """
    call_position_function = support_type.make_position_function_caller()
    if support_type is SupportType.WHOLE_LINE:
        return _make_cdf_difference_on_whole_line(
            log_density_ratio, log_density_derivative, density, cdf, cdf_complement, call_position_function
        )
    else:
        return _make_cdf_difference_on_support_with_end(
            support_type,
            log_density_ratio,
            log_density_derivative,
            density,
            cdf,
            cdf_complement,
            call_position_function,
        )


# ==================================================================================================
#  The integral on the whole line, also for direct callers
# ==================================================================================================
@numba.njit
def is_density_ratio_integral_accurate(
    log_density_derivative: Callable, offset: float, r: float, params: tuple
) -> bool:
    """Return whether `density_ratio_integral` is accurate up to ``r + offset``, by the rule of the module docstring.

    `is_density_ratio_integral_accurate` applies to a distribution on the whole line; `log_density_derivative` takes a
    position, then `params`.
    """
    # s is the derivative of log p
    s_r = log_density_derivative(r, *params)
    s_y = log_density_derivative(r + offset, *params)
    return abs(offset) * max(abs(s_r), abs(s_y)) <= _LARGEST_METRIC_OF_INTEGRAL


@numba.njit
def density_ratio_integral(log_density_ratio: Callable, offset: float, r: float, params: tuple) -> float:
    """Return the integral of ``exp(log p(r + t) - log p(r))`` over ``t`` from 0 to `offset`, by quadrature.

    `density_ratio_integral` applies to a distribution on the whole line; `log_density_ratio` takes ``(offset, r)``,
    then `params`. A caller that needs the CDF difference divided by the density at ``r`` calls `density_ratio_integral`
    directly, because that density can underflow to 0; the integral is accurate where
    `is_density_ratio_integral_accurate` holds.
    """
    total = 0.0
    for i in range(_N_NODES):
        t = 0.5 * offset * (1.0 + _GAUSS_LEGENDRE_NODES[i])
        total += _GAUSS_LEGENDRE_WEIGHTS[i] * math.exp(log_density_ratio(t, r, *params))
    return 0.5 * offset * total


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _make_cdf_difference_on_whole_line(
    log_density_ratio: Callable,
    log_density_derivative: Callable,
    density: Callable,
    cdf: Callable,
    cdf_complement: Callable,
    call_position_function: Callable,
) -> Callable:
    """Return the compiled CDF difference ``(offset, r, *params) -> F(r + offset) - F(r)`` of a whole-line distribution.

    The integral runs over the position itself, with no change of variable.
    """

    @numba.njit
    def whole_line_cdf_difference(offset: float, r: float, *params: float) -> float:
        tail_difference, can_subtract_tails_without_cancellation = _tail_difference(
            call_position_function, cdf, cdf_complement, r + offset, 0.0, r, 0.0, params
        )
        if can_subtract_tails_without_cancellation or not is_density_ratio_integral_accurate(
            log_density_derivative, offset, r, params
        ):
            return tail_difference
        else:
            return density(r, *params) * density_ratio_integral(log_density_ratio, offset, r, params)

    return whole_line_cdf_difference


def _make_cdf_difference_on_support_with_end(
    support_type: SupportType,
    log_density_ratio: Callable,
    log_density_derivative: Callable,
    density: Callable,
    cdf: Callable,
    cdf_complement: Callable,
    call_position_function: Callable,
) -> Callable:
    """Return the compiled CDF difference of a distribution whose support has an end.

    The returned function takes the arguments of `log_density_ratio`, as `support_type` lists them. The integral runs
    over the logarithm of the distance to the end nearer to ``r``: on the positive half-line its only end 0, on the unit
    interval the nearer of 0 and 1.

    ``yc`` and ``rc`` are the distances of ``y`` and ``r`` to the upper end 1, which only the unit interval has.
    """
    has_upper_end = support_type is SupportType.UNIT_INTERVAL

    # Both supports' log-density ratios are adapted to ``(y, yc, offset, r)``, so that
    # `_density_ratio_integral_in_log_variable` calls either one the same way.
    if has_upper_end:

        @numba.njit
        def adapted_log_density_ratio(y: float, yc: float, offset: float, r: float, params: tuple) -> float:
            return log_density_ratio(y, yc, offset, r, *params)

    else:

        @numba.njit
        def adapted_log_density_ratio(y: float, yc: float, offset: float, r: float, params: tuple) -> float:
            return log_density_ratio(y, offset, r, *params)

    @numba.njit
    def cdf_difference_on_support_with_end(y: float, yc: float, offset: float, r: float, params: tuple) -> float:
        rc = 1.0 - r
        tail_difference, can_subtract_tails_without_cancellation = _tail_difference(
            call_position_function, cdf, cdf_complement, y, yc, r, rc, params
        )
        # v is log(d(y)/d(r)), with d the distance to the end nearer to r; the integral runs over w = log(d(t)/d(r))
        # from 0 to v
        if has_upper_end and rc < r:
            v = log_position_ratio(yc, -offset, rc)
            signed_distance_r, signed_distance_y = -rc, -yc
        else:
            v = log_position_ratio(y, offset, r)
            signed_distance_r, signed_distance_y = r, y
        # the exponent of the integrand is log p + w, whose derivative with respect to w is signed_distance*s + 1,
        # with s the derivative of log p
        s_w_r = signed_distance_r * call_position_function(log_density_derivative, r, rc, params) + 1.0
        s_w_y = signed_distance_y * call_position_function(log_density_derivative, y, yc, params) + 1.0
        if (
            can_subtract_tails_without_cancellation
            or not abs(v) * max(abs(s_w_r), abs(s_w_y)) <= _LARGEST_METRIC_OF_INTEGRAL
        ):
            return tail_difference
        else:
            integral = _density_ratio_integral_in_log_variable(
                adapted_log_density_ratio, v, r, rc, signed_distance_r, params
            )
            return call_position_function(density, r, rc, params) * integral

    # The returned function takes the arguments of `log_density_ratio`, as `SupportType` lists them.
    if has_upper_end:

        @numba.njit
        def unit_interval_cdf_difference(y: float, yc: float, offset: float, r: float, *params: float) -> float:
            return cdf_difference_on_support_with_end(y, yc, offset, r, params)

        return unit_interval_cdf_difference

    else:

        @numba.njit
        def positive_half_line_cdf_difference(y: float, offset: float, r: float, *params: float) -> float:
            return cdf_difference_on_support_with_end(y, 0.0, offset, r, params)

        return positive_half_line_cdf_difference


@numba.njit
def _density_ratio_integral_in_log_variable(
    adapted_log_density_ratio: Callable, v: float, r: float, rc: float, signed_distance_r: float, params: tuple
) -> float:
    """Return the integral of ``exp(log p(t) - log p(r))`` over ``t`` from ``r`` to ``y``, in the log variable.

    The variable is ``w = log(d(t)/d(r))``, with ``d`` the distance to the nearer end; `v` is ``w`` at ``y``.
    `signed_distance_r` is ``d(r)`` where the nearer end is 0, and ``-d(r)`` where it is 1. Then
    ``t - r = signed_distance_r*expm1(w)`` and ``dt = signed_distance_r*exp(w)*dw``, so the integrand is
    ``exp(log p(t) - log p(r) + w)``.

    `adapted_log_density_ratio` takes ``(y, yc, offset, r)``, then `params`, with ``yc`` the distance to the upper end
    1.
    """
    total = 0.0
    for i in range(_N_NODES):
        w = 0.5 * v * (1.0 + _GAUSS_LEGENDRE_NODES[i])
        t = signed_distance_r * math.expm1(w)
        total += _GAUSS_LEGENDRE_WEIGHTS[i] * math.exp(adapted_log_density_ratio(r + t, rc - t, t, r, params) + w)
    return signed_distance_r * 0.5 * v * total


@numba.njit
def _tail_difference(
    call_position_function: Callable,
    cdf: Callable,
    cdf_complement: Callable,
    y: float,
    yc: float,
    r: float,
    rc: float,
    params: tuple,
) -> tuple[float, bool]:
    """Return ``F(y) - F(r)`` as a difference of 2 tail values, and whether they can be subtracted without cancellation.

    The tail is the one on the side of `r`: ``F`` where ``F(r) <= 1/2``, and ``1 - F`` otherwise. ``yc`` and ``rc`` are
    the distances to the upper end, which `call_position_function` passes on only on a unit interval.
    """
    # A tail function can lose precision where its value is close to 1. The CDF of the F distribution is an example:
    # where it is close to 1, it is computed from an argument that is also close to 1, and rounding that argument loses
    # precision. So a tail value above 1/2 at y is computed as 1 minus the other tail.
    cdf_r = call_position_function(cdf, r, rc, params)
    if cdf_r <= 0.5:
        cdf_y = call_position_function(cdf, y, yc, params)
        if cdf_y > 0.5:
            cdf_y = 1.0 - call_position_function(cdf_complement, y, yc, params)
        tail_value, tail_value_to_subtract = cdf_y, cdf_r
    else:
        cdf_complement_y = call_position_function(cdf_complement, y, yc, params)
        if cdf_complement_y > 0.5:
            cdf_complement_y = 1.0 - call_position_function(cdf, y, yc, params)
        tail_value, tail_value_to_subtract = call_position_function(cdf_complement, r, rc, params), cdf_complement_y
    tail_difference = tail_value - tail_value_to_subtract
    return tail_difference, can_subtract_without_cancellation(tail_value, tail_value_to_subtract)
