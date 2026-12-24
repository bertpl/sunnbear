"""This module holds the differences of 2 values of the incomplete elliptic integrals of the first and second kind.

With the parameter ``m``, the angle ``phi`` and the complementary parameter ``m1 = 1 - m`` (DLMF 19.2.4 and 19.2.5):

- the integral of the first kind ``F(phi)`` is the integral of ``1/sqrt(1 - m*sin(t)^2)`` over ``t`` from 0 to ``phi``;
- the integral of the second kind ``E(phi)`` is the integral of ``sqrt(1 - m*sin(t)^2)`` over the same range.

Both are odd in ``phi`` and always rise, by the same amount over each period ``pi`` of their integrand. For ``m1`` close
to 0, they differ at the odd multiples of ``pi/2``:

- ``F`` is a staircase with a steep step at each of them, where its slope is ``1/sqrt(m1)``;
- ``E`` has a flat point at each of them, where its slope is ``sqrt(m1)``.

The functions take ``m1``, not ``m``: they need ``1 - m`` without rounding, and ``m`` as a float64 cannot come closer to
1 than about 1e-16. They write ``1 - m*sin(t)^2`` as ``cos(t)^2 + m1*sin(t)^2``, which does not cancel.

`incomplete_elliptic_integral_first_kind_difference` and `incomplete_elliptic_integral_second_kind_difference` compute
``F(phi + u) - F(phi)`` and ``E(phi + u) - E(phi)`` without cancellation next to ``u = 0``. As ``F(0) = E(0) = 0``, a
call with ``phi = 0`` returns ``F(u)`` or ``E(u)`` itself. The 2 functions avoid the cancellation in different ways:

- **For ``F``,** the addition theorem gives an angle ``psi`` with ``F(psi) = F(phi + u) - F(phi)``. The function
  computes ``F(psi)``, so it never subtracts 2 nearly equal values.
- **For ``E``,** the terms of the addition theorem cancel next to the flat points, so the function uses 1 of 2 other
  methods:

  - where ``|u|`` is at most half the distance from ``phi`` to the nearest singularity of ``E`` in the complex plane, it
    sums the Taylor series of ``E`` about ``phi``;
  - for a larger ``|u|``, it computes the rise of ``E`` to ``phi`` from the flat point nearest to ``phi``, and the rise
    to ``phi + u`` from the flat point nearest to ``phi + u``. It subtracts the first rise from the second, and adds the
    rise of ``E`` between these 2 flat points. Next to a flat point, ``E`` changes slowly, so both rises are small there
    and their difference loses little precision.

``F`` is computed with Carlson's symmetric integral ``R_F`` (DLMF 19.16.1), and the values of ``E`` measured from a flat
point with ``R_F`` and ``R_D`` (DLMF 19.16.5).

Sources: Boost.Math's ``ellint_rf.hpp`` and ``ellint_rd.hpp``, for ``R_F`` and ``R_D``; the formulas of the NIST Digital
Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/19).
"""

# The functions `_carlson_rf` and `_carlson_rd` are ported from C++ code under the Boost Software License 1.0,
# Copyright (c) 2006 Xiaogang Zhang, 2015 John Maddock and Copyright (c) 2024 Matt Borland; THIRD_PARTY_NOTICES.md holds
# that code's copyright and license notice.

import math

import numba
import numpy as np

from sunnbear._core.utils.double_double import DD_PI, DoubleDouble, dd_mul_float, dd_sub, two_sum

# The Taylor series of E about phi is summed for |u| up to this fraction of its radius of convergence. Its terms then
# shrink at least as fast as 2^-k, so `_SERIES_MAX_N_TERMS` terms always reach `_SERIES_TOLERANCE`.
_SERIES_MAX_FRACTION_OF_RADIUS = 0.5
_SERIES_MAX_N_TERMS = 64
# The series stops once its last `_SERIES_N_SMALL_TERMS` terms are each below `_SERIES_TOLERANCE` times the sum. At a
# flat point or halfway between 2 of them, every other term is 0, so 1 small term does not show that the sum has
# converged.
_SERIES_N_SMALL_TERMS = 4
_SERIES_TOLERANCE = 2.0**-60


@numba.njit
def incomplete_elliptic_integral_first_kind_difference(u: float, phi: float, m1: float) -> float:
    """Return ``F(phi + u) - F(phi)`` for the parameter ``m = 1 - m1``, without cancellation next to ``u = 0``.

    The result is NaN for ``m1`` outside ``(0, 1]``, and where ``u`` or ``phi`` is infinite or NaN.
    """
    if not (0.0 < m1 <= 1.0 and math.isfinite(u) and math.isfinite(phi)):
        return math.nan
    else:
        # F rises by 2*K over each period pi of its integrand, with K = R_F(0, m1, 1) the complete integral of the first
        # kind (DLMF 19.25.1). v is what remains of u after its whole periods; it has the sign of u, so the 2 parts of
        # the result don't cancel
        n_periods = np.trunc(u / math.pi)
        v = dd_sub(DoubleDouble(u, 0.0), dd_mul_float(DD_PI, n_periods)).hi
        difference = _first_kind_difference_by_addition_theorem(v, phi, m1)
        if n_periods == 0.0:
            return difference
        else:
            return difference + 2.0 * n_periods * _carlson_rf(0.0, m1, 1.0)


@numba.njit
def incomplete_elliptic_integral_second_kind_difference(u: float, phi: float, m1: float) -> float:
    """Return ``E(phi + u) - E(phi)`` for the parameter ``m = 1 - m1``, without cancellation next to ``u = 0``.

    The result is NaN for ``m1`` outside ``(0, 1]``, and where ``u`` or ``phi`` is infinite or NaN.
    """
    if not (0.0 < m1 <= 1.0 and math.isfinite(u) and math.isfinite(phi)):
        return math.nan
    elif abs(u) <= _SERIES_MAX_FRACTION_OF_RADIUS * _second_kind_taylor_series_radius(phi, m1):
        return _second_kind_difference_by_taylor_series(u, phi, m1)
    else:
        # each value is measured from its own nearest flat point; E rises by 2*(E(pi) - E(pi/2)) from one flat point to
        # the next
        i, e_from_flat_point = _nearest_flat_point_index_and_second_kind_difference(DoubleDouble(phi, 0.0), m1)
        i_at_sum, e_from_flat_point_at_sum = _nearest_flat_point_index_and_second_kind_difference(two_sum(phi, u), m1)
        difference = e_from_flat_point_at_sum - e_from_flat_point
        if i_at_sum == i:
            return difference
        else:
            rise_over_half_period = _second_kind_difference_at_offset_from_flat_point(0.5 * math.pi, m1)
            return difference + 2.0 * (i_at_sum - i) * rise_over_half_period


# ==================================================================================================
#  Helpers: the integral of the first kind
# ==================================================================================================
@numba.njit
def _first_kind_difference_by_addition_theorem(u: float, phi: float, m1: float) -> float:
    """Return ``F(phi + u) - F(phi)`` for ``|u| <= pi``, as ``F(psi)``, with ``psi`` from the addition theorem.

    In terms of Jacobi's elliptic functions, ``sin(phi)``, ``cos(phi)`` and ``sqrt(1 - m*sin(phi)^2)`` are ``sn``,
    ``cn`` and ``dn`` at ``F(phi)``, so the addition theorem of these functions (DLMF 22.8.1 and 22.8.2) gives
    ``sin(psi)`` and ``cos(psi)``.

    ``psi`` lies in ``[-pi, pi]``; beyond ``pi/2`` in magnitude, ``F(psi)`` follows from ``F(pi - psi) = 2*K - F(psi)``,
    with ``K = R_F(0, m1, 1)`` the complete integral of the first kind (DLMF 19.25.1).
    """
    # --- both angles, a = phi and b = phi + u ---
    sin_a, cos_a = math.sin(phi), math.cos(phi)
    sin_u, cos_u = math.sin(u), math.cos(u)
    sin_b, cos_b = sin_a * cos_u + cos_a * sin_u, cos_a * cos_u - sin_a * sin_u
    sin_a_squared, cos_a_squared = sin_a * sin_a, cos_a * cos_a
    sin_b_squared, cos_b_squared = sin_b * sin_b, cos_b * cos_b
    delta_a = math.sqrt(cos_a_squared + m1 * sin_a_squared)
    delta_b = math.sqrt(cos_b_squared + m1 * sin_b_squared)
    # the denominator is 1 - m*sin(a)^2*sin(b)^2, written as a sum of positive terms
    denominator = cos_a_squared + sin_a_squared * cos_b_squared + m1 * sin_a_squared * sin_b_squared
    # --- sin(psi) = (p - q)/denominator ---------
    p = sin_b * cos_a * delta_a
    q = sin_a * cos_b * delta_b
    if p * q > 0.0:
        # p - q cancels, but (p^2 - q^2)/denominator equals sin(b - a)*sin(b + a)
        sin_psi = sin_u * (sin_b * cos_a + sin_a * cos_b) / (p + q)
    else:
        sin_psi = (p - q) / denominator
    # --- cos(psi) = (p + q)/denominator ---------
    p = cos_a * cos_b
    q = sin_a * sin_b * delta_a * delta_b
    if p * q < 0.0:
        # p + q cancels where a and b lie on either side of a steep step; `difference_of_squares` is q^2 - p^2
        difference_of_squares = m1 * sin_a_squared * sin_b_squared * (
            cos_a_squared * sin_b_squared + cos_b_squared * sin_a_squared + m1 * sin_a_squared * sin_b_squared
        ) - cos_a_squared * cos_b_squared * (cos_a_squared + cos_b_squared - cos_a_squared * cos_b_squared)
        cos_psi = difference_of_squares / ((q - p) * denominator)
    else:
        cos_psi = (p + q) / denominator
    # --- F(psi), by DLMF 19.25.5 ----------------
    cos_psi_squared = cos_psi * cos_psi
    value = sin_psi * _carlson_rf(cos_psi_squared, cos_psi_squared + m1 * sin_psi * sin_psi, 1.0)
    if cos_psi >= 0.0:
        return value
    else:
        return math.copysign(2.0 * _carlson_rf(0.0, m1, 1.0), u) - value


# ==================================================================================================
#  Helpers: the integral of the second kind
# ==================================================================================================
@numba.njit
def _second_kind_taylor_series_radius(phi: float, m1: float) -> float:
    """Return the radius of convergence of the Taylor series of ``E`` about ``phi``.

    It is the distance from ``phi`` to the nearest zero of ``1 - m*sin(t)^2`` in the complex plane. These zeros lie at
    the flat points, the odd multiples of ``pi/2``, plus or minus ``i*asinh(sqrt(m1/m))``.
    """
    distance_from_flat_point = math.atan2(abs(math.cos(phi)), abs(math.sin(phi)))
    if m1 == 1.0:
        # m = 0: E(phi) is phi, which has no singularity
        return math.inf
    else:
        return math.hypot(distance_from_flat_point, math.asinh(math.sqrt(m1 / (1.0 - m1))))


@numba.njit
def _second_kind_difference_by_taylor_series(u: float, phi: float, m1: float) -> float:
    """Return ``E(phi + u) - E(phi)``, by integrating the Taylor series of the derivative of ``E``.

    ``|u|`` must be at most `_SERIES_MAX_FRACTION_OF_RADIUS` times the series's radius of convergence: the sum stops
    after `_SERIES_MAX_N_TERMS` terms, even where it has not converged.

    The derivative is ``y(t) = sqrt(g(t))``, with ``g(t) = 1 - m*sin(phi + t)^2 = 1 - m/2 + m/2*cos(2*phi + 2*t)``.

    Let ``y_k`` and ``g_k`` be the terms of the Taylor series of ``y`` and ``g`` about ``t = 0``, evaluated at
    ``t = u``. The ``y_k`` follow from the ``g_k``, because ``y*y = g``:
    ``2*y_0*y_k = g_k - (sum over 0 < j < k of y_j*y_(k-j))``. The integral of ``y`` from 0 to ``u`` is
    ``u*(sum over k >= 0 of y_k/(k + 1))``.
    """
    sine, cosine = math.sin(phi), math.cos(phi)
    sin_2_phi, cos_2_phi = 2.0 * sine * cosine, (cosine - sine) * (cosine + sine)
    # scaled_cosine_derivatives[k % 4] is the k-th derivative of cos(2*phi + 2*t) at t = 0, divided by 2^k
    scaled_cosine_derivatives = (cos_2_phi, -sin_2_phi, -cos_2_phi, sin_2_phi)
    y = np.empty(_SERIES_MAX_N_TERMS)
    y[0] = math.sqrt(cosine * cosine + m1 * sine * sine)
    total = y[0]
    # at each k, factor is m/2*(2*u)^k/k!, so that factor*scaled_cosine_derivatives[k % 4] is g_k
    factor = 0.5 * (1.0 - m1)
    n_small_terms = 0
    k = 0
    while n_small_terms < _SERIES_N_SMALL_TERMS and k + 1 < _SERIES_MAX_N_TERMS:
        k += 1
        factor *= 2.0 * u / k
        numerator = factor * scaled_cosine_derivatives[k % 4]
        for j in range(1, k):
            numerator -= y[j] * y[k - j]
        y[k] = 0.5 * numerator / y[0]
        term = y[k] / (k + 1)
        total += term
        if abs(term) <= _SERIES_TOLERANCE * total:
            n_small_terms += 1
        else:
            n_small_terms = 0
    return u * total


@numba.njit
def _nearest_flat_point_index_and_second_kind_difference(phi: DoubleDouble, m1: float) -> tuple[float, float]:
    """Return the index of the flat point nearest to ``phi``, and ``E(phi)`` minus ``E`` at that flat point.

    Index ``i`` stands for the flat point ``(i + 1/2)*pi``.
    """
    i = np.floor(phi.hi / math.pi)
    offset = dd_sub(phi, dd_mul_float(DD_PI, i + 0.5))
    return i, _second_kind_difference_at_offset_from_flat_point(offset.hi, m1)


@numba.njit
def _second_kind_difference_at_offset_from_flat_point(w: float, m1: float) -> float:
    """Return ``E(pi/2 + w) - E(pi/2)`` for ``|w| <= pi/2``.

    This difference is the integral of ``sqrt(D)`` over ``t`` from 0 to ``w``, with ``D = sin(t)^2 + m1*cos(t)^2``.
    ``sqrt(D)`` equals ``m1/sqrt(D) + (1 - m1)*sin(t)^2/sqrt(D)``, and Carlson's integrals give the integrals of these 2
    terms, with ``d = cos(w)^2 + sin(w)^2/m1``, as

        sqrt(m1)*sin(w)*R_F(cos(w)^2, d, 1) + (1 - m1)/(3*sqrt(m1))*sin(w)^3*R_D(cos(w)^2, d, 1)

    Both terms have the sign of ``w``, so nothing cancels.
    """
    sine, cosine = math.sin(w), math.cos(w)
    sqrt_m1 = math.sqrt(m1)
    cosine_squared = cosine * cosine
    d = cosine_squared + sine * sine / m1
    first_term = sqrt_m1 * sine * _carlson_rf(cosine_squared, d, 1.0)
    second_term = (1.0 - m1) / (3.0 * sqrt_m1) * sine**3 * _carlson_rd(cosine_squared, d, 1.0)
    return first_term + second_term


# ==================================================================================================
#  Helpers: Carlson's symmetric integrals
# ==================================================================================================
@numba.njit
def _carlson_rf(x: float, y: float, z: float) -> float:
    """Return Carlson's integral ``R_F(x, y, z)`` for arguments of at least 0, of which at most 1 is 0.

    The duplication theorem (DLMF 19.26.18) brings the 3 arguments closer together without changing the integral, until
    a Taylor series in their relative differences (DLMF 19.36.1) gives the integral to float64
    accuracy.

    The function ports Boost.Math's ``ellint_rf_imp`` of ``ellint_rf.hpp``, without its special cases for equal
    arguments and for an argument of 0, which the general case covers too.
    """
    mean = (x + y + z) / 3.0
    first_mean = mean
    largest_deviation = max(abs(mean - x), abs(mean - y), abs(mean - z))
    scaled_deviation = (3.0 * 2.0**-52) ** (-1.0 / 8.0) * largest_deviation
    x_n, y_n, z_n = x, y, z
    factor = 1.0
    # Each pass divides the differences between the arguments by 4. The loop ends once the terms that the Taylor series
    # leaves out, of order 8 in the relative differences, are below the rounding error of float64.
    while scaled_deviation >= mean:
        sqrt_x, sqrt_y, sqrt_z = math.sqrt(x_n), math.sqrt(y_n), math.sqrt(z_n)
        shift = sqrt_x * sqrt_y + sqrt_x * sqrt_z + sqrt_y * sqrt_z
        mean = 0.25 * (mean + shift)
        x_n, y_n, z_n = 0.25 * (x_n + shift), 0.25 * (y_n + shift), 0.25 * (z_n + shift)
        scaled_deviation *= 0.25
        factor *= 0.25
    dx = factor * (first_mean - x) / mean
    dy = factor * (first_mean - y) / mean
    dz = -dx - dy
    e2 = dx * dy - dz * dz
    e3 = dx * dy * dz
    series = (
        1.0
        + e3 * (1.0 / 14.0 + 3.0 * e3 / 104.0)
        + e2 * (-1.0 / 10.0 + e2 / 24.0 - 3.0 * e3 / 44.0 - 5.0 * e2 * e2 / 208.0 + e2 * e3 / 16.0)
    )
    return series / math.sqrt(mean)


@numba.njit
def _carlson_rd(x: float, y: float, z: float) -> float:
    """Return Carlson's integral ``R_D(x, y, z)`` for ``x`` and ``y`` of at least 0, not both 0, and ``z > 0``.

    The method is that of `_carlson_rf`, but each duplication step (DLMF 19.26.20) also adds a term to the integral.

    The function ports Boost.Math's ``ellint_rd_imp`` of ``ellint_rd.hpp``, without its special cases for equal
    arguments and for an argument of 0, which the general case covers too.
    """
    mean = (x + y + 3.0 * z) / 5.0
    first_mean = mean
    largest_deviation = max(abs(mean - x), abs(mean - y), abs(mean - z))
    scaled_deviation = 1.2 * (2.0**-54) ** (-1.0 / 8.0) * largest_deviation
    x_n, y_n, z_n = x, y, z
    factor = 1.0
    sum_of_terms = 0.0
    # Each pass divides the differences between the arguments by 4. The loop ends once the terms that the Taylor series
    # leaves out, of order 8 in the relative differences, are below the rounding error of float64.
    while scaled_deviation >= mean:
        sqrt_x, sqrt_y, sqrt_z = math.sqrt(x_n), math.sqrt(y_n), math.sqrt(z_n)
        shift = sqrt_x * sqrt_y + sqrt_x * sqrt_z + sqrt_y * sqrt_z
        sum_of_terms += factor / (sqrt_z * (z_n + shift))
        mean = 0.25 * (mean + shift)
        x_n, y_n, z_n = 0.25 * (x_n + shift), 0.25 * (y_n + shift), 0.25 * (z_n + shift)
        scaled_deviation *= 0.25
        factor *= 0.25
    dx = factor * (first_mean - x) / mean
    dy = factor * (first_mean - y) / mean
    dz = -(dx + dy) / 3.0
    e2 = dx * dy - 6.0 * dz * dz
    e3 = (3.0 * dx * dy - 8.0 * dz * dz) * dz
    e4 = 3.0 * (dx * dy - dz * dz) * dz * dz
    e5 = dx * dy * dz * dz * dz
    series = (
        1.0
        - 3.0 * e2 / 14.0
        + e3 / 6.0
        + 9.0 * e2 * e2 / 88.0
        - 3.0 * e4 / 22.0
        - 9.0 * e2 * e3 / 52.0
        + 3.0 * e5 / 26.0
        - e2 * e2 * e2 / 16.0
        + 3.0 * e3 * e3 / 40.0
        + 3.0 * e2 * e4 / 20.0
        + 45.0 * e2 * e2 * e3 / 272.0
        - 9.0 * (e3 * e4 + e2 * e5) / 68.0
    )
    return factor * series / (mean * math.sqrt(mean)) + 3.0 * sum_of_terms
