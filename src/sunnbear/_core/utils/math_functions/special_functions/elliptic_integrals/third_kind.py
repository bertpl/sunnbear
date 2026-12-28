"""This module holds the difference of 2 values of the incomplete and of the complete elliptic integral of the 3rd kind.

With the parameters ``m`` and ``n``, the angle ``phi``, and ``m1 = 1 - m`` and ``n1 = 1 - n``, the incomplete integral
``Pi(n; phi | m)`` is the integral of ``1/((1 - n*sin(t)^2)*sqrt(1 - m*sin(t)^2))`` over ``t`` from 0 to ``phi`` (DLMF
19.2.7, which writes ``alpha^2`` for ``n`` and ``k^2`` for ``m``).

The complete integral ``Pi(n | m)`` is the value of the incomplete integral at ``phi = pi/2`` (DLMF 19.2.8).

For ``m1 > 0`` and ``n1 > 0``, the integrand is positive and finite, so ``Pi(n; phi | m)`` always rises, by the same
amount over each period ``pi`` of the integrand. The integral can have 2 kinds of steep steps:

- for ``m1`` or ``n1`` close to 0, a step at each odd multiple of ``pi/2``, where the slope is ``1/(n1*sqrt(m1))``;
- for a large ``n1``, a step at each multiple of ``pi``, where the slope is 1. The slope is about ``1/n1`` between the
  steps.

The functions take ``m1`` and ``n1``, not ``m`` and ``n``: they need ``1 - m`` and ``1 - n`` without rounding, and a
float64 below 1 cannot come closer to 1 than about 1e-16. They write ``1 - m*sin(t)^2`` as ``cos(t)^2 + m1*sin(t)^2``,
and ``1 - n*sin(t)^2`` in the same way, which does not cancel.

Each function computes its difference as the integral of a positive function, so that nothing cancels where the 2 values
are nearly equal.

`incomplete_elliptic_integral_third_kind_difference` integrates from ``phi`` to ``phi + offset``:

- It splits a long range into segments, each around 1 multiple of ``pi/2``, because the steps lie at these multiples.
  In a segment, ``t`` is the angle measured from the segment's multiple. The angles are reduced to their offset from a
  multiple in double-double arithmetic, so that ``t`` keeps its relative accuracy next to a step.
- In each segment, it substitutes ``tan(t) = scale*sinh(v)``, where ``scale`` is about the width of the step, and 1 if
  there is none.

  As a function of ``v``, the integrand is smooth at a scale of about 1, however steep the step is: all its
  singularities in the complex plane have the imaginary part ``pi/2`` or ``-pi/2``, or lie further from the real axis.
- It integrates over ``v`` by Gauss-Legendre quadrature (DLMF 3.5(v)), on panels of at most a fixed width.

`complete_elliptic_integral_third_kind_difference` takes the factor ``offset = m1 - m1_at_root`` out of the difference
of the 2 integrands. With ``T = tan(t)``, ``A = sqrt(1 + m1*T^2)`` and ``B = sqrt(1 + m1_at_root*T^2)``, that leaves

    Pi(n | 1 - m1) - Pi(n | 1 - m1_at_root)
        = -offset*(integral over T from 0 to infinity of T^2*sqrt(1 + T^2)/((1 + n1*T^2)*A*B*(A + B)))

The function integrates over ``v = log(T)`` by the trapezoidal rule. As a function of ``v``, the integrand falls
exponentially in both directions, and its singularities lie at a distance of at least ``pi/2`` from the real axis, so
the error of the trapezoidal rule falls exponentially with ``1/step`` (DLMF 3.5.5).

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/19 and
https://dlmf.nist.gov/3.5).
"""

import math

import numba
import numpy as np

from sunnbear._core.utils.double_double import DD_PI, DoubleDouble, dd_add_float, dd_mul_float, dd_sub, two_sum
from sunnbear._core.utils.math_functions.special_functions.nearest_multiple import nearest_multiple_index_and_offset

# The accuracy of the difference of the incomplete integral is verified for m1 and n1 in this range, which lies just
# inside the range of float64.
_LOWEST_M1_OR_N1_OF_INCOMPLETE_INTEGRAL = 1e-300
_HIGHEST_N1_OF_INCOMPLETE_INTEGRAL = 1e300
# The accuracy of the difference of the complete integral is verified for m1 and n1 in this range. Within it, no product
# of the quadrature overflows or underflows.
_LOWEST_M1_OR_N1_OF_COMPLETE_INTEGRAL = 1e-100
_HIGHEST_M1_OR_N1_OF_COMPLETE_INTEGRAL = 1e100
# Up to this |phi| and |offset|, float64 holds the index of the multiple of pi/2 nearest to an angle exactly.
_HIGHEST_ABS_ANGLE = 2.0**50
_DD_HALF_PI = DoubleDouble(0.5 * DD_PI.hi, 0.5 * DD_PI.lo)
# A range that ends at most this far from the multiple of pi/2 nearest to phi is integrated as 1 segment. So a range
# that is split at the odd multiples of pi/4 is always at least about pi/8 long, and the rounding errors of about 1e-16
# in the lengths of its segments don't matter.
_HIGHEST_ABS_T_OF_1_SEGMENT = 0.375 * math.pi
# The singularities of the integrand lie at least pi/2 from each panel. For a panel of this width, the error of
# Gauss-Legendre quadrature with N nodes then falls as 4.4^(-2*N), and `_GAUSS_LEGENDRE_N_NODES` nodes leave a relative
# error below 1e-16.
_GAUSS_LEGENDRE_HIGHEST_PANEL_WIDTH = 1.5
_GAUSS_LEGENDRE_N_NODES = 14
_GAUSS_LEGENDRE_NODES, _GAUSS_LEGENDRE_WEIGHTS = np.polynomial.legendre.leggauss(_GAUSS_LEGENDRE_N_NODES)
# The error of the trapezoidal rule falls as exp(-pi^2/step), because the singularities lie at least pi/2 from the real
# axis. It is largest where n1, m1 and m1_at_root are equal, so that their singularities coincide. This step leaves a
# relative error below 1e-16 there.
_TRAPEZOIDAL_STEP = 0.22
# The sum covers the range of v in which the integrand changes from one exponential growth rate to another, plus this
# margin on both sides.
#
# Below that range, the integrand falls as exp(3*v), so the terms left out are below 1e-16 times the sum. Above it, the
# integrand falls as exp(-v), and a geometric series gives the sum of the terms left out.
_TRAPEZOIDAL_MARGIN = 13.0


@numba.njit
def incomplete_elliptic_integral_third_kind_difference(offset: float, phi: float, m1: float, n1: float) -> float:
    """Return ``Pi(n; phi + offset | m) - Pi(n; phi | m)`` for ``m = 1 - m1`` and ``n = 1 - n1``.

    The result has a relative accuracy of 1e-14, also next to ``offset = 0`` and on a steep step.

    The function reduces ``phi`` and ``phi + offset`` to their offsets from a multiple of ``pi/2`` with an absolute
    error of about 1e-32 times the angle. The accuracy of 1e-14 therefore holds as long as this error is small compared
    to the width of a step, which is about the smallest of ``sqrt(m1)``, ``sqrt(n1)`` and ``1/sqrt(n1)``.

    The result can overflow to infinity where both ``m1`` and ``n1`` are close to 0. It is NaN:

    - for ``m1`` outside ``[1e-300, 1]``;
    - for ``n1`` outside ``[1e-300, 1e300]``;
    - where ``|offset|`` or ``|phi|`` is above ``2^50``;
    - where an argument is NaN.
    """
    if not (
        abs(offset) <= _HIGHEST_ABS_ANGLE
        and abs(phi) <= _HIGHEST_ABS_ANGLE
        and _LOWEST_M1_OR_N1_OF_INCOMPLETE_INTEGRAL <= m1 <= 1.0
        and _LOWEST_M1_OR_N1_OF_INCOMPLETE_INTEGRAL <= n1 <= _HIGHEST_N1_OF_INCOMPLETE_INTEGRAL
    ):
        return math.nan
    # t_start and t_end are phi and phi + offset, measured from multiple i of pi/2
    i, t_start = nearest_multiple_index_and_offset(phi, _DD_HALF_PI)
    t_end = dd_add_float(t_start, offset)
    if abs(t_end.hi) <= _HIGHEST_ABS_T_OF_1_SEGMENT:
        return _integral_around_multiple_of_half_pi(i, t_start.hi, t_end.hi, offset, m1, n1)
    else:
        # t_end is measured from its own nearest multiple instead, which lies n_multiples further
        n_multiples = np.floor(t_end.hi / _DD_HALF_PI.hi + 0.5)
        t_end = dd_sub(t_end, dd_mul_float(_DD_HALF_PI, n_multiples))
        direction = math.copysign(1.0, offset)
        t_border = direction * 0.25 * math.pi
        # --- first and last segment -------------
        difference = _integral_around_multiple_of_half_pi(
            i, t_start.hi, t_border, t_border - t_start.hi, m1, n1
        ) + _integral_around_multiple_of_half_pi(i + n_multiples, -t_border, t_end.hi, t_end.hi + t_border, m1, n1)
        # --- whole segments between them --------
        # the integral over a whole segment depends only on whether its multiple is even or odd, and the 2 kinds
        # alternate, so the loop integrates only the first whole segment of each kind, j = 1 and j = 2; the 2 halves of
        # a segment have the same integral
        n_whole_segments = abs(n_multiples) - 1.0
        for j in range(1, 3):
            n_segments_of_kind = (n_whole_segments + 2 - j) // 2
            if n_segments_of_kind > 0.0:
                integral_over_half_segment = _integral_around_multiple_of_half_pi(
                    i + j * direction, 0.0, t_border, t_border, m1, n1
                )
                difference += n_segments_of_kind * 2.0 * integral_over_half_segment
        return difference


@numba.njit
def complete_elliptic_integral_third_kind_difference(m1: float, offset: float, m1_at_root: float, n1: float) -> float:
    """Return ``Pi(n | 1 - m1) - Pi(n | 1 - m1_at_root)`` for ``offset = m1 - m1_at_root`` and ``n = 1 - n1``.

    ``m1`` and ``m1_at_root`` are 2 complementary parameters, each above 0. For ``m1 > 1``, the parameter ``m = 1 - m1``
    is negative, and for ``n1 > 1``, so is ``n``. The result has a relative accuracy of 1e-14, also next to ``offset =
    0``.

    The function takes both ``m1`` and ``offset``, because computing 1 of them from the other can lose precision: ``m1 -
    m1_at_root`` loses it next to ``offset = 0``, and ``m1_at_root + offset`` loses it where ``m1`` is much smaller than
    ``m1_at_root``.

    The result is NaN where ``m1``, ``m1_at_root`` or ``n1`` is outside ``[1e-100, 1e100]``, or an argument is infinite
    or NaN.
    """
    if not (
        _LOWEST_M1_OR_N1_OF_COMPLETE_INTEGRAL <= m1 <= _HIGHEST_M1_OR_N1_OF_COMPLETE_INTEGRAL
        and _LOWEST_M1_OR_N1_OF_COMPLETE_INTEGRAL <= m1_at_root <= _HIGHEST_M1_OR_N1_OF_COMPLETE_INTEGRAL
        and _LOWEST_M1_OR_N1_OF_COMPLETE_INTEGRAL <= n1 <= _HIGHEST_M1_OR_N1_OF_COMPLETE_INTEGRAL
        and math.isfinite(offset)
    ):
        return math.nan
    # the integrand changes from one exponential growth rate to another where s = 1/T^2 = exp(-2*v) equals 1, m1,
    # m1_at_root or n1
    lowest, highest = min(1.0, m1, m1_at_root, n1), max(1.0, m1, m1_at_root, n1)
    range_of_v = 2.0 * _TRAPEZOIDAL_MARGIN + 0.5 * math.log(highest / lowest)
    n_steps = math.ceil(range_of_v / _TRAPEZOIDAL_STEP)
    s = highest * math.exp(2.0 * _TRAPEZOIDAL_MARGIN)
    factor_per_step = math.exp(-2.0 * _TRAPEZOIDAL_STEP)
    total = 0.0
    rounding_error = 0.0
    term = 0.0
    for _ in range(n_steps + 1):
        # this is the integrand over v, T^3*sqrt(1 + T^2)/((1 + n1*T^2)*A*B*(A + B)), in terms of s; a and b are A/T
        # and B/T
        a, b = math.sqrt(s + m1), math.sqrt(s + m1_at_root)
        term = math.sqrt(s * (1.0 + s)) / ((s + n1) * ((s + m1) * b + (s + m1_at_root) * a))
        # over a long range of v, hundreds of nearly equal terms can be small compared to the sum; the rounding errors
        # of their additions then have the same sign, so they are collected
        total_and_error = two_sum(total, term)
        total = total_and_error.hi
        rounding_error += total_and_error.lo
        s *= factor_per_step
    # each term left out is exp(-step) times the one before it
    terms_left_out = term / math.expm1(_TRAPEZOIDAL_STEP)
    return -offset * _TRAPEZOIDAL_STEP * (total + (rounding_error + terms_left_out))


# ==================================================================================================
#  Helpers: the incomplete integral
# ==================================================================================================
@numba.njit
def _integral_around_multiple_of_half_pi(
    i: float, t_start: float, t_end: float, length: float, m1: float, n1: float
) -> float:
    """Return the integral of the integrand of ``Pi`` over angles from ``i*pi/2 + t_start`` to ``i*pi/2 + t_end``.

    ``length`` is ``t_end - t_start``, which the caller knows without the rounding error of that difference. Where it is
    negative, so is the result.
    """
    if i % 2.0 == 0.0:
        first_factor, second_factor = 1.0, 1.0
    else:
        # cos(t)^2 and sin(t)^2 are swapped here, so the integrand equals 1/(n1*sqrt(m1)) times the integrand around 0
        # with 1/m1 and 1/n1 in place of m1 and n1
        m1, n1 = 1.0 / m1, 1.0 / n1
        first_factor, second_factor = math.sqrt(m1), n1
    if (t_start < 0.0) == (t_end < 0.0):
        t_near, t_far = min(abs(t_start), abs(t_end)), max(abs(t_start), abs(t_end))
        integral = _integral_over_nonnegative_angles(t_near, t_far, abs(length), m1, n1, first_factor, second_factor)
    else:
        # the integrand is even in t
        integral = 0.0
        for t in (abs(t_start), abs(t_end)):
            integral += _integral_over_nonnegative_angles(0.0, t, t, m1, n1, first_factor, second_factor)
    return math.copysign(integral, length)


# With this error model, numba does not check each divisor for 0. That check would keep LLVM from evaluating 2 nodes at
# once, and no divisor of this function is 0.
@numba.njit(error_model="numpy")
def _integral_over_nonnegative_angles(
    t_near: float, t_far: float, length: float, m1: float, n1: float, first_factor: float, second_factor: float
) -> float:
    """Return the integral of ``Pi``'s integrand from ``t_near`` to ``t_far``, times ``first_factor*second_factor``.

    The integrand is ``1/((cos(t)^2 + n1*sin(t)^2)*sqrt(cos(t)^2 + m1*sin(t)^2))``, and ``m1`` can be above 1. The
    angles satisfy ``0 <= t_near <= t_far < pi/2``, and ``length`` is ``t_far - t_near``.

    With ``T = tan(t) = scale*sinh(v)``, the integral is that of
    ``scale*cosh(v)*sqrt((1 + T^2)/(1 + m1*T^2))/(1 + n1*T^2)`` over ``v``.

    The factors are either both 1, or ``sqrt(m1)`` and ``n1``. The function takes them because the integral without them
    can underflow float64 where the result does not.
    """
    if length == 0.0:
        return 0.0
    # --- range of v -----------------------------
    # with this scale, each singularity, at T^2 = -1, -1/m1 or -1/n1, has sinh(v)^2 <= -1, so |Im(v)| >= pi/2
    scale = 1.0 / math.sqrt(max(1.0, m1, n1))
    cos_near, cos_far = math.cos(t_near), math.cos(t_far)
    sinh_near, sinh_far = math.sin(t_near) / (scale * cos_near), math.sin(t_far) / (scale * cos_far)
    cosh_near, cosh_far = math.sqrt(1.0 + sinh_near * sinh_near), math.sqrt(1.0 + sinh_far * sinh_far)
    # v_far - v_near is the asinh of sinh_far*cosh_near - sinh_near*cosh_far. That difference would cancel, so it is
    # computed as sinh_far - sinh_near times a quotient of sums; sinh_far - sinh_near follows from length without
    # cancellation
    sinh_difference = math.sin(length) / (scale * cos_near * cos_far)
    range_of_v = math.asinh(sinh_difference * ((sinh_far + sinh_near) / (sinh_far * cosh_near + sinh_near * cosh_far)))
    # --- quadrature -----------------------------
    n_panels = max(1, math.ceil(range_of_v / _GAUSS_LEGENDRE_HIGHEST_PANEL_WIDTH))
    half_width = 0.5 * range_of_v / n_panels
    # the nodes lie at the same offsets from the start of every panel, so the exponentials of these offsets are computed
    # only once
    exp_node_offsets = np.empty(_GAUSS_LEGENDRE_N_NODES)
    for k in range(_GAUSS_LEGENDRE_N_NODES):
        exp_node_offsets[k] = math.exp(half_width * (1.0 + _GAUSS_LEGENDRE_NODES[k]))
    factor_per_panel = math.exp(2.0 * half_width)
    # exp_v_of_panel collects rounding errors from panel to panel; they hardly count, because the panels start at
    # v_near, and the integrand does not rise over a long range of v
    exp_v_of_panel = sinh_near + cosh_near
    total = 0.0
    for _ in range(n_panels):
        sum_over_panel = 0.0
        for k in range(_GAUSS_LEGENDRE_N_NODES):
            exp_v = exp_v_of_panel * exp_node_offsets[k]
            exp_minus_v = 1.0 / exp_v
            tangent = 0.5 * scale * (exp_v - exp_minus_v)
            tangent_squared = tangent * tangent
            two_cosh_v = exp_v + exp_minus_v
            square_root = math.sqrt((1.0 + tangent_squared) / (1.0 + m1 * tangent_squared))
            sum_over_panel += _GAUSS_LEGENDRE_WEIGHTS[k] * two_cosh_v * square_root / (1.0 + n1 * tangent_squared)
        total += sum_over_panel
        exp_v_of_panel *= factor_per_panel
    # in this order, no product underflows or overflows where the result does not
    return 0.5 * half_width * total * (scale * first_factor) * second_factor
