"""This module holds the density and log-density functions of the Irwin-Hall distribution.

They are:

- the density and its difference between 2 positions;
- the log-density, its difference between 2 positions and its derivative.

The functions use ``p = M_n``, the density of the sum of ``n`` independent random variables uniform on ``[0, 1]``,
on the support ``[0, n]``. ``M_n`` is a polynomial of degree ``n - 1`` between each 2 consecutive integers; those
integers are its knots, where its ``(n - 1)``th derivative jumps.

The textbook sum ``sum((-1)^k*C(n, k)*(y - k)^(n - 1))/(n - 1)!`` cancels badly as ``n`` grows, so the functions
evaluate ``M_n`` by the B-spline recursion of `irwin_hall_density`, whose terms are all positive, and the difference
of 2 values next to each other by the recursion of differences of `irwin_hall_density_difference`.
"""

import math

import numba
import numpy as np


@numba.njit
def irwin_hall_density(y: float, n: int) -> float:
    """Return the Irwin-Hall density ``M_n(y)`` by the B-spline recursion, whose terms are all positive.

    ``M_n`` is the cardinal B-spline of order ``n``: ``M_1`` is the indicator of ``[0, 1)``, and
    ``M_m(z) = (z*M_(m-1)(z) + (m - z)*M_(m-1)(z - 1))/(m - 1)``.
    """
    values = np.zeros(n + 2)
    for k in range(n + 1):
        if 0.0 <= y - k < 1.0:
            values[k] = 1.0
    # values[k] holds M at y - k; each order m updates it in place, in increasing k, so that values[k + 1] still holds
    # M_(m-1)
    for m in range(2, n + 1):
        for k in range(n + 1):
            z = y - k
            values[k] = (z * values[k] + (m - z) * values[k + 1]) / (m - 1)
    return values[0]


@numba.njit
def irwin_hall_density_difference(y: float, u: float, r: float, n: int) -> float:
    """Return ``M_n(y) - M_n(r)``, with ``M_n`` the Irwin-Hall density of `irwin_hall_density` and ``u = y - r``.

    For ``|u| <= 1`` the difference ``Delta_m(z) = M_m(z + u) - M_m(z)`` follows the recursion of ``M_m`` with 1 more
    term:

        Delta_m(z) = (z*Delta_(m-1)(z) + (m - z)*Delta_(m-1)(z - 1) + u*(M_(m-1)(z + u) - M_(m-1)(z + u - 1)))/(m - 1)

    Every term is a multiple of ``u``, so the difference keeps full precision next to ``u = 0``. For a larger ``|u|``
    that recursion's terms grow far beyond the difference, and the function subtracts the 2 values of ``M_n``.

    The sign of ``u``, not the value of ``y``, decides on which side of a knot ``y`` lies when the recursion sets up
    ``M_1``: next to a knot at ``r``, ``y`` can round onto the knot while ``u`` is not 0, and the side of ``y`` must
    agree with the sign of ``u``.
    """
    if abs(u) > 1.0:
        return irwin_hall_density(y, n) - irwin_hall_density(r, n)
    else:
        values_at_y = np.zeros(n + 2)
        differences = np.zeros(n + 2)
        for k in range(n + 1):
            if k - r <= u < k + 1 - r:
                values_at_y[k] = 1.0
                differences[k] = 1.0
            if 0.0 <= r - k < 1.0:
                differences[k] -= 1.0
        for m in range(2, n + 1):
            for k in range(n + 1):
                z = r - k
                differences[k] = (
                    z * differences[k] + (m - z) * differences[k + 1] + u * (values_at_y[k] - values_at_y[k + 1])
                ) / (m - 1)
                z_at_y = y - k
                values_at_y[k] = (z_at_y * values_at_y[k] + (m - z_at_y) * values_at_y[k + 1]) / (m - 1)
        return differences[0]


@numba.njit
def irwin_hall_log_density(y: float, n: int) -> float:
    """Return ``log M_n(y)``, or minus infinity where ``M_n(y)`` is 0 or underflows to 0."""
    density = irwin_hall_density(y, n)
    if density > 0.0:
        return math.log(density)
    else:
        return -math.inf


@numba.njit
def irwin_hall_log_density_ratio(y: float, u: float, r: float, n: int) -> float:
    """Return ``log M_n(y) - log M_n(r)``, with full precision next to ``u = y - r = 0``, for ``M_n(r) > 0``.

    The ratio is ``log1p`` of `irwin_hall_density_difference` over ``M_n(r)``, unless that argument lies at or below
    -1/2: there the 2 values differ by more than a factor 2, and their logarithms are subtracted. `u` is ``y - r``,
    which the caller computes with full precision next to ``y = r``.
    """
    relative_change = irwin_hall_density_difference(y, u, r, n) / irwin_hall_density(r, n)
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
