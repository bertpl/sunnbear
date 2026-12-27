"""This module holds the density, log-density and CDF functions of the Irwin-Hall distribution.

The functions use ``p = M_n``, the density of the sum of ``n`` independent random variables uniform on ``[0, 1]``,
on the support ``[0, n]``. ``M_n`` is a polynomial of degree ``n - 1`` between each 2 consecutive integers; those
integers are its knots, where its ``(n - 1)``th derivative jumps. ``M_n`` is normalized: no constant divides it.

The textbook sum ``sum((-1)^k*C(n, k)*(y - k)^(n - 1))/(n - 1)!`` cancels badly as ``n`` grows, so the functions
evaluate ``M_n`` by the B-spline recursion of `irwin_hall_density`, whose terms are all positive, and the difference
of ``M_n`` between 2 nearby positions by the recursion of differences of `irwin_hall_density_difference`.

The CDF is ``F_n(y) = sum over k >= 0 of M_(n+1)(y - k)``: the derivative of each term is ``M_n(y - k) -
M_n(y - k - 1)``, so the sum's derivative telescopes to ``M_n(y)``. The CDF functions therefore run the same 2
recursions 1 order further, and sum over ``k``.
"""

import math

import numba
import numpy as np


@numba.njit
def irwin_hall_density(y: float, n: int) -> float:
    """Return the Irwin-Hall density ``M_n(y)``, the cardinal B-spline of order ``n``."""
    return _b_spline_values(y, n)[0]


@numba.njit
def irwin_hall_density_difference(y: float, offset: float, r: float, n: int) -> float:
    """Return ``M_n(y) - M_n(r)``, with ``M_n`` the Irwin-Hall density of `irwin_hall_density` and ``offset = y - r``.

    For ``|offset| <= 1`` the difference comes from the recursion of differences of `_b_spline_differences`, which keeps
    full precision next to ``offset = 0``. For a larger ``|offset|`` that recursion's terms grow far beyond the
    difference, and the function subtracts the 2 values of ``M_n``.
    """
    if abs(offset) > 1.0:
        return irwin_hall_density(y, n) - irwin_hall_density(r, n)
    else:
        return _b_spline_differences(y, offset, r, n)[0]


@numba.njit
def irwin_hall_log_density(y: float, n: int) -> float:
    """Return ``log M_n(y)``, or minus infinity where ``M_n(y)`` is 0 or underflows to 0."""
    density = irwin_hall_density(y, n)
    if density > 0.0:
        return math.log(density)
    else:
        return -math.inf


@numba.njit
def irwin_hall_log_density_ratio(y: float, offset: float, r: float, n: int) -> float:
    """Return ``log M_n(y) - log M_n(r)``, with full precision next to ``offset = y - r = 0``, for ``M_n(r) > 0``.

    The ratio is ``log1p`` of `irwin_hall_density_difference` over ``M_n(r)``, unless that argument lies at or below
    -1/2: there the 2 values differ by more than a factor 2, and their logarithms are subtracted. `offset` is ``y - r``,
    which the caller computes with full precision next to ``y = r``.
    """
    relative_change = irwin_hall_density_difference(y, offset, r, n) / irwin_hall_density(r, n)
    if relative_change > -0.5:
        return math.log1p(relative_change)
    else:
        return irwin_hall_log_density(y, n) - irwin_hall_log_density(r, n)


@numba.njit
def irwin_hall_log_density_derivative(y: float, n: int) -> float:
    """Return the derivative of ``log M_n`` at `y`, ``(M_(n-1)(y) - M_(n-1)(y - 1))/M_n(y)``, for ``n >= 2``.

    The numerator is the derivative of ``M_n``. For ``n = 2`` it jumps at each knot, where the function returns its
    value from the right.
    """
    return (irwin_hall_density(y, n - 1) - irwin_hall_density(y - 1.0, n - 1)) / irwin_hall_density(y, n)


@numba.njit
def irwin_hall_cdf(y: float, n: int) -> float:
    """Return the CDF ``F_n(y)`` at ``0 <= y <= n``, the sum of ``M_(n+1)(y - k)`` over ``k``.

    The terms of the sum are all positive, so it keeps its relative precision in the lower tail; in the upper tail,
    ``F_n(n - y)`` gives ``1 - F_n(y)`` with that precision.
    """
    return np.sum(_b_spline_values(y, n + 1))


@numba.njit
def irwin_hall_cdf_difference(y: float, distance_to_upper_end: float, offset: float, r: float, n: int) -> float:
    """Return ``F_n(y) - F_n(r)`` for ``0 < r < n``, with full precision next to ``offset = y - r = 0``.

    Past a support end, ``F_n`` is 0 or 1. Inside the support, the function computes the difference in the lower half
    of the support:

    - for ``r <= n/2``, as the sum over ``k`` of ``M_(n+1)(y - k) - M_(n+1)(r - k)``: from the recursion of
      differences of `_b_spline_differences` for ``|offset| <= 1``, and from the 2 values of `irwin_hall_cdf` otherwise;
    - for ``r > n/2``, as minus the difference at ``n - y`` and ``n - r``, by the density's symmetry, so that the
      differences stay in the lower half, where their terms do not cancel.

    `distance_to_upper_end` is ``n - y``, and `offset` is ``y - r``, which the caller computes with full precision next
    to ``y = r``.
    """
    if y <= 0.0:
        return -irwin_hall_cdf(r, n)
    elif distance_to_upper_end <= 0.0:
        # 1 - F_n(r) = F_n(n - r), by the density's symmetry about n/2
        return irwin_hall_cdf(n - r, n)
    elif r <= 0.5 * n:
        return _lower_half_cdf_difference(y, offset, r, n)
    else:
        # n - r is exact for r in [n/2, n]
        return -_lower_half_cdf_difference(distance_to_upper_end, -offset, n - r, n)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _lower_half_cdf_difference(y: float, offset: float, r: float, n: int) -> float:
    """Return ``F_n(y) - F_n(r)`` for ``r <= n/2``, as `irwin_hall_cdf_difference` describes."""
    if abs(offset) > 1.0:
        return irwin_hall_cdf(y, n) - irwin_hall_cdf(r, n)
    else:
        return np.sum(_b_spline_differences(y, offset, r, n + 1))


@numba.njit
def _b_spline_values(y: float, order: int) -> np.ndarray:
    """Return the array of ``M_order(y - k)`` for ``k`` from 0 to `order` + 1, by the B-spline recursion.

    ``M_1`` is the indicator of ``[0, 1)``, and ``M_m(z) = (z*M_(m-1)(z) + (m - z)*M_(m-1)(z - 1))/(m - 1)``; every
    term of the recursion is positive.
    """
    values = np.zeros(order + 2)
    for k in range(order + 1):
        if 0.0 <= y - k < 1.0:
            values[k] = 1.0
    # values[k] holds M_m(y - k); each order m updates the array in place, in increasing k, so that values[k + 1] still
    # holds M_(m-1)(y - k - 1) when values[k] is updated
    for m in range(2, order + 1):
        for k in range(order + 1):
            z = y - k
            values[k] = (z * values[k] + (m - z) * values[k + 1]) / (m - 1)
    return values


@numba.njit
def _b_spline_differences(y: float, offset: float, r: float, order: int) -> np.ndarray:
    """Return the array of ``M_order(y - k) - M_order(r - k)`` for ``k`` from 0 to `order` + 1, for ``|offset| <= 1``.

    The difference ``Delta_m(z) = M_m(z + offset) - M_m(z)`` follows the recursion of ``M_m`` with 1 more term:

        Delta_m(z) = (z*Delta_(m-1)(z) + (m - z)*Delta_(m-1)(z - 1) + offset*(M_(m-1)(z + offset) - M_(m-1)(z + offset -
        1)))/(m - 1)

    Every term is a multiple of ``offset``, so each difference keeps full precision next to ``offset = 0``.

    The sign of ``offset``, not the value of ``y``, decides on which side of a knot ``y`` lies when the recursion sets
    up ``M_1``: next to a knot at ``r``, ``y`` can round onto the knot while ``offset`` is not 0, and the side of ``y``
    must agree with the sign of ``offset``.
    """
    values_at_y = np.zeros(order + 2)
    differences = np.zeros(order + 2)
    for k in range(order + 1):
        if k - r <= offset < k + 1 - r:
            values_at_y[k] = 1.0
            differences[k] = 1.0
        if 0.0 <= r - k < 1.0:
            differences[k] -= 1.0
    for m in range(2, order + 1):
        for k in range(order + 1):
            z = r - k
            differences[k] = (
                z * differences[k] + (m - z) * differences[k + 1] + offset * (values_at_y[k] - values_at_y[k + 1])
            ) / (m - 1)
            z_at_y = y - k
            values_at_y[k] = (z_at_y * values_at_y[k] + (m - z_at_y) * values_at_y[k + 1]) / (m - 1)
    return differences
