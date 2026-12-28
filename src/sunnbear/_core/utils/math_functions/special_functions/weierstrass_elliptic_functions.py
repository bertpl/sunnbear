"""This module holds the Weierstrass functions ``p``, ``zeta`` and ``sigma`` of a rectangular lattice, on the real axis.

A lattice is the set of all sums of whole multiples of 2 periods. Here the periods are 2, along the real axis, and
``2*omega_3``, along the imaginary axis, so the lattice points on the real axis are the even numbers.

The nome ``q = exp(i*pi*omega_3)``, between 0 and 1, sets the period along the imaginary axis:
``omega_3 = i*(-ln(q))/pi``.

On the real axis:

- ``p`` has a pole of 2nd order at each even number, and repeats with period 2. Between 2 poles, it falls to its lowest
  value at the odd number, and rises again as the mirror image of its fall.
- ``zeta`` has a pole of 1st order at each even number, with ``zeta' = -p``. From one period to the next, it changes by
  the constant ``2*eta_1``, with ``eta_1 = zeta(1)`` (DLMF 23.2.11 and 23.2.12).
- ``sigma`` has a zero at each even number, with ``sigma'/sigma = zeta``. A shift of x by a period multiplies it by
  ``-exp(2*eta_1*(x + 1))`` (DLMF 23.2.15).

The functions take ``q1 = 1 - q``, not ``q``: ``q`` as a float64 cannot come closer to 1 than about 1e-16. They take
``x`` as a double-double, so that ``x`` can lie closer to an even number than any float64 does. The offset ``s`` of
``x`` from the nearest even number is computed without cancellation.

All 3 functions follow from the 1st Jacobi theta function of ``v = pi*x/2`` and the nome ``q``:

- ``sigma(x) = exp(eta_1*x^2/2) * theta_1(v)/(pi/2*theta_1'(0))`` (DLMF 23.6.9);
- ``zeta(x) = eta_1*x + pi/2*theta_1'(v)/theta_1(v)`` (DLMF 23.6.13);
- ``p(x) - p(r) = -sigma(x + r)*sigma(x - r)/(sigma(x)*sigma(r))^2`` (DLMF 23.10.3). The exponentials of the 4 values
  of ``sigma`` cancel, which leaves a product of values of ``theta_1``;
- ``eta_1 = -pi^2/12*theta_1'''(0)/theta_1'(0)`` (DLMF 23.6.8).

The product for ``p(x) - p(r)`` keeps its relative accuracy next to ``x = r``, and also where both ``x`` and ``r`` are
close to 1, the lowest point of ``p``. A difference of the terms of the series of ``p`` (DLMF 23.8.1) would lose digits
there, because the slope of ``p`` is 0 at its lowest point.

``theta_1`` is computed from 1 of 2 series:

- for a small ``q``, from its Fourier series (DLMF 20.2.1), whose terms fall as ``q^(k*(k + 1))``;
- for a larger ``q``, from the Fourier series for the same lattice with its 2 periods swapped (DLMF 20.7.30). Its nome
  is ``exp(pi^2/ln(q))``, which is small where ``q`` is close to 1. The argument of the sines is then imaginary, so they
  become hyperbolic sines.

Each hyperbolic sine is computed without its growing exponential factor, so that nothing overflows, and the 3 functions
combine these factors into 1 exponential.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/23).
"""

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble, dd_add_float, dd_sub_float

from .nearest_multiple import nearest_multiple_index_and_offset

_PERIOD = DoubleDouble(2.0, 0.0)
# This is 1 - exp(-pi), the q1 at which the nomes of the lattice and of the lattice with its periods swapped are both
# exp(-pi), so that their 2 series converge equally fast.
_LOWEST_Q1_OF_FOURIER_SERIES = 0.9567860817362277
# For a nome up to exp(-pi), the terms of each series beyond this number are below 1e-20 times its sum.
_N_TERMS = 4
# The value of `_sinh_growth_rate` is about 5/q1, which overflows below a q1 of about 3e-308; this limit leaves room for
# its multiples.
_LOWEST_Q1 = 2.0**-1000
# Up to this |x|, the `lo` part of x is at most 1/8, so the even number nearest to the `hi` part is close enough to x
# for the series to converge fast.
_HIGHEST_ABS_X = 2.0**50
# `math.exp` raises an error above 709.78.
_HIGHEST_EXPONENT = 709.0


@numba.njit
def weierstrass_p_difference(x: DoubleDouble, offset: float, r: float, q1: float) -> float:
    """Return ``p(x) - p(r)`` for ``offset = x - r`` and ``0 < r <= 1``, to a relative accuracy of 1e-12.

    The accuracy also holds next to a pole, and next to each root: ``2*j + r`` and ``2*j - r`` for every whole ``j``.
    For ``0 < x < 1``, the function uses the given ``offset``, because the caller may know it more precisely than ``x``
    and ``r`` give it; elsewhere, it computes the offset from the nearest root itself.

    The result is infinite at a pole, which is an even number. It is NaN:

    - for ``r`` outside ``(0, 1]``;
    - for ``q1`` outside ``[2^-1000, 1)``;
    - for ``|x|`` above 2^50;
    - where an argument is infinite or NaN.
    """
    if not (_is_in_range(x, q1) and 0.0 < r <= 1.0 and math.isfinite(offset)):
        return math.nan
    n_periods, offset_from_pole = _nearest_lattice_point_index_and_offset(x)
    if offset_from_pole.hi == 0.0:
        return math.inf

    # --- the 4 arguments of theta_1 -------------
    # p is even, so p(x) = p(s) for the distance s from x to the nearest pole
    if offset_from_pole.hi > 0.0:
        s = offset_from_pole
    else:
        s = DoubleDouble(-offset_from_pole.hi, -offset_from_pole.lo)
    if n_periods == 0.0 and offset_from_pole.hi > 0.0:
        s_minus_r = offset
    else:
        s_minus_r = dd_sub_float(s, r).hi
    s_plus_r = s.hi + r
    if s_plus_r > 1.0:
        # both series give the same value at s + r and at 2 - (s + r), which keeps its digits where s and r are near 1
        s_plus_r = 2.0 * (1.0 - r) - s_minus_r

    # --- the product ----------------------------
    if q1 >= _LOWEST_Q1_OF_FOURIER_SERIES:
        q = 1.0 - q1
        theta_at_s, _ = _theta_1_and_derivative(s.hi, q)
        theta_at_r, _ = _theta_1_and_derivative(r, q)
        theta_at_s_plus_r, _ = _theta_1_and_derivative(s_plus_r, q)
        theta_at_s_minus_r, _ = _theta_1_and_derivative(s_minus_r, q)
        theta_first_derivative_at_0, _ = _theta_1_first_and_third_derivative_at_0(q)
        factor = 0.5 * math.pi * theta_first_derivative_at_0
    else:
        rate = _sinh_growth_rate(q1)
        theta_at_s, _ = _scaled_hyperbolic_theta_1_and_derivative(s.hi, rate)
        theta_at_r, _ = _scaled_hyperbolic_theta_1_and_derivative(r, rate)
        theta_at_s_plus_r, _ = _scaled_hyperbolic_theta_1_and_derivative(s_plus_r, rate)
        theta_at_s_minus_r, _ = _scaled_hyperbolic_theta_1_and_derivative(s_minus_r, rate)
        theta_first_derivative_at_0, _ = _theta_1_first_and_third_derivative_at_0(math.exp(-2.0 * rate))
        # the exponential comes from the factors that the 4 scaled values leave out
        factor = rate * theta_first_derivative_at_0 * math.exp(-rate * min(s.hi, r))
    # in this order, no intermediate result overflows unless the final one does, and a factor of 0 is never multiplied
    # by an infinite one
    product_of_ratios = -(theta_at_s_minus_r / theta_at_s) * (theta_at_s_plus_r / theta_at_r)
    return product_of_ratios * factor / theta_at_r * factor / theta_at_s


@numba.njit
def weierstrass_zeta(x: DoubleDouble, q1: float) -> float:
    """Return ``zeta(x)``, with an absolute error of a few units in the last place of the largest term of its sum.

    So the function keeps its relative accuracy next to a pole, but not next to a zero, where the terms cancel.

    The result is NaN:

    - at a pole, which is an even number;
    - for ``q1`` outside ``[2^-1000, 1)``;
    - for ``|x|`` above 2^50;
    - where an argument is infinite or NaN.
    """
    if not _is_in_range(x, q1):
        return math.nan
    n_periods, s = _nearest_lattice_point_index_and_offset(x)
    if s.hi == 0.0:
        return math.nan
    elif q1 >= _LOWEST_Q1_OF_FOURIER_SERIES:
        q = 1.0 - q1
        theta, theta_derivative = _theta_1_and_derivative(s.hi, q)
        theta_first_derivative_at_0, theta_third_derivative_at_0 = _theta_1_first_and_third_derivative_at_0(q)
        eta_1 = -(math.pi**2) / 12.0 * theta_third_derivative_at_0 / theta_first_derivative_at_0
        return eta_1 * x.hi + 0.5 * math.pi * theta_derivative / theta
    else:
        # with the periods swapped, zeta minus its linear term rises by 2*rate over each period (DLMF 23.2.14)
        rate = _sinh_growth_rate(q1)
        theta, theta_derivative = _scaled_hyperbolic_theta_1_and_derivative(s.hi, rate)
        theta_first_derivative_at_0, theta_third_derivative_at_0 = _theta_1_first_and_third_derivative_at_0(
            math.exp(-2.0 * rate)
        )
        linear_term = rate * x.hi / 3.0 * theta_third_derivative_at_0 / theta_first_derivative_at_0
        return rate * (theta_derivative / theta + 2.0 * n_periods + linear_term)


@numba.njit
def weierstrass_sigma(x: DoubleDouble, q1: float) -> float:
    """Return ``sigma(x)``, to a relative accuracy of 5e-12 for ``|x|`` up to 42, also next to its zeros.

    The zeros are the even numbers. The relative error comes from the rounding of the exponent of ``sigma``, so for a
    larger ``|x|``, it grows in proportion to ``x^2``, to 4e-11 at ``|x| = 122``.

    The result is infinite, with the sign of ``sigma``, where the exponential factor of ``sigma`` overflows, and 0 where
    it underflows. It is NaN for ``q1`` outside ``[2^-1000, 1)``, for ``|x|`` above 2^50, and where an argument is
    infinite or NaN.
    """
    if not _is_in_range(x, q1):
        return math.nan
    n_periods, s = _nearest_lattice_point_index_and_offset(x)
    if s.hi == 0.0:
        return 0.0

    # --- sigma = quotient*exp(exponent) ---------
    if q1 >= _LOWEST_Q1_OF_FOURIER_SERIES:
        q = 1.0 - q1
        theta, _ = _theta_1_and_derivative(s.hi, q)
        theta_first_derivative_at_0, theta_third_derivative_at_0 = _theta_1_first_and_third_derivative_at_0(q)
        quotient = theta / (0.5 * math.pi * theta_first_derivative_at_0)
        exponent = -(math.pi**2) / 24.0 * theta_third_derivative_at_0 / theta_first_derivative_at_0 * x.hi * x.hi
    else:
        rate = _sinh_growth_rate(q1)
        theta, _ = _scaled_hyperbolic_theta_1_and_derivative(s.hi, rate)
        theta_first_derivative_at_0, theta_third_derivative_at_0 = _theta_1_first_and_third_derivative_at_0(
            math.exp(-2.0 * rate)
        )
        quotient = theta / (rate * theta_first_derivative_at_0)
        # rate*|s| is the exponent that the scaled value leaves out; the shift by n_periods periods adds `shift_term`
        shift_term = 2.0 * n_periods * (n_periods + s.hi)
        quadratic_term = rate * x.hi * x.hi / 6.0 * theta_third_derivative_at_0 / theta_first_derivative_at_0
        exponent = rate * (abs(s.hi) + shift_term + quadratic_term)

    # --- the sign alternates between periods ----
    if n_periods % 2.0 == 1.0:
        quotient = -quotient
    if exponent > _HIGHEST_EXPONENT:
        return math.copysign(math.inf, quotient)
    else:
        return quotient * math.exp(exponent)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _is_in_range(x: DoubleDouble, q1: float) -> bool:
    """Return whether `x` and `q1` lie in the range of the functions of this module; NaN does not."""
    return abs(x.hi) <= _HIGHEST_ABS_X and _LOWEST_Q1 <= q1 < 1.0


@numba.njit
def _nearest_lattice_point_index_and_offset(x: DoubleDouble) -> tuple[float, DoubleDouble]:
    """Return the whole number ``j`` with ``2*j`` nearest to ``x.hi``, as a float, and the offset ``x - 2*j``."""
    n_periods, offset_of_hi = nearest_multiple_index_and_offset(x.hi, _PERIOD)
    return n_periods, dd_add_float(offset_of_hi, x.lo)


@numba.njit
def _sinh_growth_rate(q1: float) -> float:
    """Return ``rate = pi/(2*|omega_3|) = -pi^2/(2*ln(q))``, which describes the lattice with its periods swapped.

    The series of ``theta_1`` for that lattice is a sum of ``sinh((2*k + 1)*rate*x)``, and its nome is ``exp(-2*rate)``.
    """
    return -(math.pi**2) / (2.0 * math.log1p(-q1))


@numba.njit
def _theta_1_and_derivative(s: float, q: float) -> tuple[float, float]:
    """Return ``theta_1(v)`` and ``theta_1'(v)`` at ``v = pi*s/2``, both divided by ``2*q^(1/4)``, from DLMF 20.2.1.

    The nome `q` must be at most ``exp(-pi)``.
    """
    theta = 0.0
    derivative = 0.0
    # the loop runs from the last term to the first, as in Horner's scheme: the power of q in term k + 1 is q^(2*k + 2)
    # times the power of q in term k
    for k in range(_N_TERMS - 1, -1, -1):
        power_of_q = q ** (2 * k + 2)
        angle = (2 * k + 1) * 0.5 * math.pi * s
        theta = math.sin(angle) - power_of_q * theta
        derivative = (2 * k + 1) * math.cos(angle) - power_of_q * derivative
    return theta, derivative


@numba.njit
def _scaled_hyperbolic_theta_1_and_derivative(s: float, rate: float) -> tuple[float, float]:
    """Return the sums of `_theta_1_and_derivative` with the lattice's periods swapped, both times ``exp(-rate*|s|)``.

    The nome is ``exp(-2*rate)``, and the sine and cosine of ``(2*k + 1)*pi*s/2`` become the hyperbolic sine and cosine
    of ``(2*k + 1)*rate*s``. ``|s|`` must be at most about 1, so that the terms shrink fast.
    """
    abs_s = abs(s)
    theta = 0.0
    derivative = 0.0
    for k in range(_N_TERMS - 1, -1, -1):
        # this factor is the ratio of the powers of the nome in terms k + 1 and k, times exp(2*rate*|s|) for the faster
        # growth of term k + 1
        ratio = math.exp(-2.0 * rate * (2 * k + 2 - abs_s))
        # sinh(z) and cosh(z), both times 2*exp(-z), are -expm1(-2*z) and 2 + expm1(-2*z)
        expm1 = math.expm1(-2.0 * (2 * k + 1) * rate * abs_s)
        theta = -0.5 * expm1 - ratio * theta
        derivative = (2 * k + 1) * (1.0 + 0.5 * expm1) - ratio * derivative
    return math.copysign(theta, s), derivative


@numba.njit
def _theta_1_first_and_third_derivative_at_0(q: float) -> tuple[float, float]:
    """Return ``theta_1'(0)`` and ``theta_1'''(0)``, both divided by ``2*q^(1/4)``.

    The nome `q` must be at most ``exp(-pi)``.
    """
    first_derivative = 0.0
    third_derivative = 0.0
    for k in range(_N_TERMS - 1, -1, -1):
        power_of_q = q ** (2 * k + 2)
        first_derivative = (2 * k + 1) - power_of_q * first_derivative
        third_derivative = -((2 * k + 1) ** 3) - power_of_q * third_derivative
    return first_derivative, third_derivative
