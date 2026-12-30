"""This module holds the Jacobi theta function ``theta_1(x, q)``, and the difference of 2 values of ``theta_3(x, q)``.

``q`` is the nome, a parameter between 0 and 1. The functions take ``q1 = 1 - q``, because a float64 cannot hold a ``q``
that is closer to 1 than about 1e-16.

- ``theta_1`` is odd, and a shift of x by the half period ``pi`` changes only its sign, so its zeros are the multiples
  of ``pi``.
- ``theta_3`` is even, positive and has the period ``pi``. Its crests are the multiples of ``pi``, and its lowest points
  lie halfway between them. The closer ``q`` is to 1, the narrower the peaks around the crests.

The module computes the offset of ``x`` from the nearest multiple of ``pi`` in double-double arithmetic, so that both
functions keep their relative accuracy next to a zero, also for an ``x`` many periods away from 0. From the offset's
absolute value ``s``, the module then computes the function in 1 of 2 ways:

- for a small ``q``, from its Fourier series (DLMF 20.2.1 and 20.2.3), whose terms fall as ``q^(k*(k + 1))`` for
  ``theta_1`` and as ``q^(k^2)`` for ``theta_3``;
- for a larger ``q``, from the sum of Gaussian functions that Jacobi's imaginary transformation gives (DLMF 20.7.30 and
  20.7.32). The Fourier series would need many terms there, and these terms would cancel: at ``q = 0.99``, their sum
  next to a zero of ``theta_1`` is only about 10^-106 times the size of the largest term.

`jacobi_theta_3_difference` computes ``theta_3(x) - theta_3(r)`` without subtracting 2 nearly equal values:

- **Next to a root,** the function subtracts the 2 series term by term: each term at ``r`` from the same term at ``s``.
  It writes each of these differences as a product with a factor that is 0 at ``s = r``.
- **Next to a crest or a lowest point,** the slope of ``theta_3`` nears 0, although the slopes of the single Gaussian
  functions do not. So the function measures ``x`` and ``r`` from a center: the crest, or the lowest point if both lie
  closer to it.

  Before it computes the difference, it adds the 2 Gaussian functions whose peaks lie at the same distance on either
  side of the center.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/20).
"""

import math

import numba

from sunnbear._core.utils.double_double import DD_PI, DoubleDouble, dd_sub, dd_sub_float

from .nearest_multiple import nearest_multiple_index_and_offset

# This is exp(-pi), the q at which the Fourier series and the sum of Gaussian functions converge equally fast. Up to
# this q, `_N_TERMS_OF_FOURIER_SERIES` terms of either Fourier series leave an error below 1e-40.
_HIGHEST_Q_OF_FOURIER_SERIES = 0.04321391826377225
_N_TERMS_OF_FOURIER_SERIES = 5
# A sum of Gaussian functions stops at a term below this fraction of the sum, which is too small to change the sum.
_NEGLIGIBLE_FRACTION_OF_SUM = 1e-17
# The accuracy of both functions is verified up to `_HIGHEST_ABS_X`.
_HIGHEST_ABS_X = 1e12
# This is pi/2, the distance from a crest of theta_3 to the lowest points next to it.
_DD_HALF_PI = DoubleDouble(0.5 * DD_PI.hi, 0.5 * DD_PI.lo)


@numba.njit
def jacobi_theta_1(x: float, q1: float) -> float:
    """Return ``theta_1(x, q)`` for the nome ``q = 1 - q1``, with its relative accuracy kept next to its zeros.

    ``theta_1(x, q) = 2*q^(1/4)*(sin(x) - q^2*sin(3*x) + q^6*sin(5*x) - ...)``. For a ``q1`` below about 0.003, the
    function underflows to 0 around each zero.

    The relative error is below 1e-12 for ``q1`` from 1e-4 on. Below 1e-4, the peaks are so narrow that the rounding of
    ``x`` affects the result, and the error grows as ``1/sqrt(q1)``, to about 3e-11 at 1e-7, the lowest ``q1`` that is
    verified.

    The function returns NaN:

    - for ``q1`` outside ``(0, 1)``;
    - for ``|x|`` above 1e12, where its accuracy is not verified;
    - when an argument is NaN.
    """
    if not (0.0 < q1 < 1.0 and abs(x) <= _HIGHEST_ABS_X):
        return math.nan
    n_half_periods, offset = nearest_multiple_index_and_offset(x, DD_PI)
    q = 1.0 - q1
    if q <= _HIGHEST_Q_OF_FOURIER_SERIES:
        abs_theta_1 = _theta_1_by_fourier_series(abs(offset.hi), q)
    else:
        # -log(q) is computed from q1, because the rounding of q loses precision for a q1 close to 0
        abs_theta_1 = _theta_1_by_gaussian_sum(abs(offset.hi), -math.log1p(-q1))
    # theta_1 is positive right of an even multiple of pi, and left of an odd one
    is_n_half_periods_odd = n_half_periods % 2.0 == 1.0
    if is_n_half_periods_odd == (offset.hi < 0.0):
        return abs_theta_1
    else:
        return -abs_theta_1


@numba.njit
def jacobi_theta_3_difference(x: float, offset: float, r: float, q1: float) -> float:
    """Return ``theta_3(x, q) - theta_3(r, q)`` for the nome ``q = 1 - q1`` and ``offset = x - r``.

    ``theta_3(x, q) = 1 + 2*q*cos(2*x) + 2*q^4*cos(4*x) + 2*q^9*cos(6*x) + ...``. As a function of ``x``, the difference
    has its roots at ``r`` and ``-r``, with ``0 < r <= pi/2``, and at every location that lies a multiple of ``pi`` away
    from 1 of them. At ``r = pi/2``, a lowest point, it does not change sign.

    The function takes both ``x`` and ``offset``, because computing 1 of them from the other can lose precision:
    ``x - r`` loses it next to the root ``r``, and ``r + offset`` loses it where ``x`` is much smaller than ``r``.

    The relative accuracy is about 1e-12, also next to a root, and where ``r`` and ``x`` lie next to a crest or a lowest
    point. For ``q1`` close to 0, the difference underflows to 0 where ``x`` and ``r`` both lie far from a crest.

    The result is NaN:

    - for ``q1`` outside ``(0, 1)``;
    - for ``r`` outside ``(0, pi/2]``;
    - for ``|x|`` above 1e12, where the accuracy is not verified;
    - where an argument is infinite or NaN.
    """
    if not (0.0 < q1 < 1.0 and 0.0 < r <= _DD_HALF_PI.hi and abs(x) <= _HIGHEST_ABS_X and math.isfinite(offset)):
        return math.nan
    # --- distance of x from its nearest crest ---
    n_periods, offset_from_crest = nearest_multiple_index_and_offset(x, DD_PI)
    if offset_from_crest.hi < 0.0:
        distance_from_crest = DoubleDouble(-offset_from_crest.hi, -offset_from_crest.lo)
    else:
        distance_from_crest = offset_from_crest
    if n_periods == 0.0 and x > 0.0:
        distance_from_crest_minus_r = offset
    else:
        distance_from_crest_minus_r = dd_sub_float(distance_from_crest, r).hi
    # --- distances of x and r from a center -----
    # the centers are the nearest crests, or the nearest lowest points if both x and r lie closer to a lowest point
    is_center_a_crest = min(distance_from_crest.hi, r) <= 0.5 * _DD_HALF_PI.hi
    if is_center_a_crest:
        distance_of_x = distance_from_crest.hi
        distance_of_r = r
        distance_of_x_minus_distance_of_r = distance_from_crest_minus_r
    else:
        distance_of_x = dd_sub(_DD_HALF_PI, distance_from_crest).hi
        distance_of_r = dd_sub_float(_DD_HALF_PI, r).hi
        distance_of_x_minus_distance_of_r = -distance_from_crest_minus_r
    # --- series ---------------------------------
    q = 1.0 - q1
    if q <= _HIGHEST_Q_OF_FOURIER_SERIES:
        return _theta_3_difference_by_fourier_series(
            distance_of_r, distance_of_x_minus_distance_of_r, is_center_a_crest, q
        )
    else:
        minus_log_q = -math.log1p(-q1)
        return _theta_3_difference_by_gaussian_sum(
            distance_of_x, distance_of_r, distance_of_x_minus_distance_of_r, is_center_a_crest, minus_log_q
        )


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _theta_1_by_fourier_series(s: float, q: float) -> float:
    """Return ``theta_1(s, q)`` for ``0 <= s <= pi/2`` and ``q <= _HIGHEST_Q_OF_FOURIER_SERIES``, from DLMF 20.2.1."""
    total = 0.0
    # the loop runs from the last term to the first, as in Horner's scheme: the power of q in term k + 1 is q^(2*k + 2)
    # times the power of q in term k
    for k in range(_N_TERMS_OF_FOURIER_SERIES - 1, -1, -1):
        total = math.sin((2 * k + 1) * s) - q ** (2 * k + 2) * total
    return 2.0 * math.sqrt(math.sqrt(q)) * total


@numba.njit
def _theta_1_by_gaussian_sum(s: float, minus_log_q: float) -> float:
    """Return ``theta_1(s, q)`` for ``0 <= s <= pi/2`` and ``q > _HIGHEST_Q_OF_FOURIER_SERIES``, as a sum of Gaussians.

    With ``L = minus_log_q``, which is ``-log(q)``, and with ``p_k = (k + 1/2)*pi`` as the location of peak ``k`` right
    of 0, the function is ``sqrt(pi/L)`` times the sum over ``k >= 0`` of
    ``(-1)^k*(exp(-(s - p_k)^2/L) - exp(-(s + p_k)^2/L))``.
    """
    total = 0.0
    term = math.inf
    k = 0
    # each term is smaller than the one before it, so the loop stops once a term is too small to change the sum
    while abs(term) > _NEGLIGIBLE_FRACTION_OF_SUM * abs(total):
        p_k = (k + 0.5) * math.pi
        # the term's 2 exponentials are combined with expm1, so that they don't cancel next to the zero at 0
        term = (1 - 2 * (k % 2)) * math.exp(-((s - p_k) ** 2) / minus_log_q) * -math.expm1(-4.0 * s * p_k / minus_log_q)
        total += term
        k += 1
    return math.sqrt(math.pi / minus_log_q) * total


@numba.njit
def _theta_3_difference_by_fourier_series(
    distance_of_r: float, distance_of_x_minus_distance_of_r: float, is_center_a_crest: bool, q: float
) -> float:
    """Return ``theta_3(x, q) - theta_3(r, q)`` for ``q <= _HIGHEST_Q_OF_FOURIER_SERIES``, from DLMF 20.2.3.

    A center is a crest or a lowest point of ``theta_3``. ``distance_of_r`` is the distance of ``r`` from its center,
    and ``distance_of_x`` is that of ``x`` from its own center, which is of the same kind.

    The difference of 2 cosines is a product of 2 sines, so for a crest as the center, the result is the sum over
    ``k >= 1`` of ``-4*q^(k^2)*sin(k*(distance_of_x + distance_of_r))*sin(k*(distance_of_x - distance_of_r))``.

    For a lowest point, ``-q`` takes the place of ``q``, because a shift of x by ``pi/2`` changes the sign of
    ``cos(2*k*x)`` for each odd ``k``.
    """
    # this form of distance_of_x + distance_of_r keeps its relative accuracy where x and r are both close to the center
    sum_of_distances = 2.0 * distance_of_r + distance_of_x_minus_distance_of_r
    if is_center_a_crest:
        signed_q = q
    else:
        signed_q = -q
    total = 0.0
    for k in range(_N_TERMS_OF_FOURIER_SERIES, 0, -1):
        amplitude = 4.0 * signed_q ** (k * k)
        total -= amplitude * math.sin(k * sum_of_distances) * math.sin(k * distance_of_x_minus_distance_of_r)
    return total


@numba.njit
def _theta_3_difference_by_gaussian_sum(
    distance_of_x: float,
    distance_of_r: float,
    distance_of_x_minus_distance_of_r: float,
    is_center_a_crest: bool,
    minus_log_q: float,
) -> float:
    """Return ``theta_3(x, q) - theta_3(r, q)`` for ``q > _HIGHEST_Q_OF_FOURIER_SERIES``, as a sum of Gaussians.

    With ``L = -log(q)``, ``theta_3(x, q)`` is ``sqrt(pi/L)`` times the sum over all integers ``k`` of
    ``exp(-(x - k*pi)^2/L)``.

    ``distance_of_x`` and ``distance_of_r`` are the distances of ``x`` and ``r`` from their centers, 2 crests or 2
    lowest points.

    Around a center, the peaks come in pairs, 1 on either side at the same distance ``p``. A pair adds
    ``A(d) = exp(-(p - d)^2/L) + exp(-(p + d)^2/L)`` to the sum at the distance ``d`` from the center.

    The function sums ``A(longer_distance) - A(shorter_distance)`` over the pairs, for the longer and the shorter one of
    the 2 distances. As ``A(d) = 2*exp(-(p^2 + d^2)/L)*cosh(2*p*d/L)``, this difference is a rise, from the change in
    ``cosh``, minus a fall, from the change in ``exp(-d^2/L)``.

    The function computes the rise and the fall each as a product with a factor that nears 0 as the 2 distances near
    each other. The fall is below 0.8 times the rise, so subtracting it loses little precision.
    """
    shorter_distance = min(distance_of_x, distance_of_r)
    longer_distance = max(distance_of_x, distance_of_r)
    longer_minus_shorter_distance = abs(distance_of_x_minus_distance_of_r)
    # this form of distance_of_x + distance_of_r keeps its relative accuracy where both are close to 0
    sum_of_distances = 2.0 * distance_of_r + distance_of_x_minus_distance_of_r
    # this is exp(-longer_distance^2/L)/exp(-shorter_distance^2/L) - 1, which is negative
    relative_change = math.expm1(-sum_of_distances * longer_minus_shorter_distance / minus_log_q)
    if is_center_a_crest:
        # the peak at the center is not part of a pair
        total = math.exp(-shorter_distance * shorter_distance / minus_log_q) * relative_change
        p = math.pi
    else:
        total = 0.0
        p = 0.5 * math.pi
    term = math.inf
    # each term is smaller than the one before it, so the loop stops once a term is too small to change the sum
    while abs(term) > _NEGLIGIBLE_FRACTION_OF_SUM * abs(total):
        # the exponentials of cosh are combined with exp(-(p^2 + longer_distance^2)/L), because cosh itself can overflow
        rise = (
            math.exp(-((p - longer_distance) ** 2) / minus_log_q)
            * math.expm1(-2.0 * p * sum_of_distances / minus_log_q)
            * math.expm1(-2.0 * p * longer_minus_shorter_distance / minus_log_q)
        )
        pair_at_shorter_distance = math.exp(-((p - shorter_distance) ** 2) / minus_log_q)
        pair_at_shorter_distance += math.exp(-((p + shorter_distance) ** 2) / minus_log_q)
        fall = -pair_at_shorter_distance * relative_change
        term = rise - fall
        total += term
        p += math.pi
    # pi/L would overflow for the smallest q1, so the function takes 2 square roots
    sign = math.copysign(1.0, distance_of_x_minus_distance_of_r)
    return sign * math.sqrt(math.pi) / math.sqrt(minus_log_q) * total
