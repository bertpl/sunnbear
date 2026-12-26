"""This module holds the cosine integral ``Ci``, and the sine integral ``Si`` minus its limit ``pi/2``.

``Si(x)`` is the integral of ``sin(t)/t`` over ``t`` from 0 to ``x`` (DLMF 6.2.9), and ``Ci(x)`` is minus the integral
of ``cos(t)/t`` over ``t`` from ``x`` to infinity (DLMF 6.2.11). For ``x > 0``:

- ``Si`` rises from 0 to a first maximum, about 1.85 at ``x = pi``, and then oscillates about its limit ``pi/2``;
- ``Ci`` rises from minus infinity at its logarithmic singularity at 0 to a first maximum, about 0.47 at
  ``x = pi/2``, and then oscillates about its limit 0.

The waves of both have a height of about ``1/x``.

The module gives ``Si(x) - pi/2``, not ``Si(x)``, because a caller that subtracts ``pi/2`` from ``Si(x)`` loses the
accuracy of the difference where ``Si`` is close to its limit. The DLMF calls this difference ``si(x)`` (6.2.10).

Both functions compute their value in 1 of these ways, depending on the range of ``x``:

- **from 1 to 4 for ``Si - pi/2``, from 0.4865 to 4 for ``Ci``, and within 0.5 of each later zero up to the 6th:** a
  Taylor series from `sine_and_cosine_integral_taylor_segments`, because the terms of the formulas below cancel there;
- **below 4 elsewhere:** the Cephes Math Library's rational approximations ``Si(x) = x*P(x^2)/Q(x^2)`` and
  ``Ci(x) = gamma + ln(x) + x^2*P(x^2)/Q(x^2)``, with ``gamma`` the Euler-Mascheroni constant;
- **above 4 elsewhere:** ``Si(x) - pi/2 = -(f*cos(x) + g*sin(x))`` and ``Ci(x) = f*sin(x) - g*cos(x)`` (DLMF 6.2.19 and
  6.2.20), with Cephes's rational approximations of the auxiliary functions ``f`` and ``g``, which do not oscillate.

Both functions are within 6 ulps, also next to their first 6 zeros. Next to a later zero, the 2 terms of the last
formula cancel, and the error stays below ``1e-15/x``. The slope there is about ``1/x``, so the error moves the zero by
less than the spacing of the floats.

Sources: the function ``sici`` of the Cephes Math Library, in SciPy's translation into C++; the formulas of the NIST
Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/6).
"""

# The rational approximations of this module are ported from C++ code under the BSD 3-Clause license, © 2024 SciPy,
# itself translated from the Cephes Math Library, © Stephen L. Moshier; THIRD_PARTY_NOTICES.md holds that code's
# copyright and license notice.

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble

from .polynomials import evaluate_monic_polynomial, evaluate_polynomial, evaluate_polynomial_in_ascending_powers
from .sine_and_cosine_integral_taylor_segments import CI_SEGMENTS, SI_MINUS_HALF_PI_SEGMENTS, TaylorSegment

_HALF_PI = DoubleDouble(1.5707963267948966, 6.123233995736766e-17)
_EULER_MASCHERONI = 0.5772156649015329

# fmt: off
# The coefficient tuples hold each polynomial's coefficients from the highest power down. A tuple marked `monic` goes
# to `evaluate_monic_polynomial`, which evaluates a polynomial whose leading coefficient is 1, so the tuple omits that
# coefficient.
_SI_NUMERATOR = (
    -8.39167827910303881427e-11, 4.62591714427012837309e-8, -9.75759303843632795789e-6, 9.76945438170435310816e-4,
    -4.13470316229406538752e-2, 1.00000000000000000302e0,
)
_SI_DENOMINATOR = (
    2.03269266195951942049e-12, 1.27997891179943299903e-9, 4.41827842801218905784e-7, 9.96412122043875552487e-5,
    1.42085239326149893930e-2, 9.99999999999999996984e-1,
)
_CI_NUMERATOR = (
    2.02524002389102268789e-11, -1.35249504915790756375e-8, 3.59325051419993077021e-6, -4.74007206873407909465e-4,
    2.89159652607555242092e-2, -1.00000000000000000080e0,
)
_CI_DENOMINATOR = (
    4.07746040061880559506e-12, 3.06780997581887812692e-9, 1.23210355685883423679e-6, 3.17442024775032769882e-4,
    5.10028056236446052392e-2, 4.00000000000000000080e0,
)
_F_NUMERATOR_BELOW_8 = (
    4.23612862892216586994e0, 5.45937717161812843388e0, 1.62083287701538329132e0, 1.67006611831323023771e-1,
    6.81020132472518137426e-3, 1.08936580650328664411e-4, 5.48900223421373614008e-7,
)
_F_DENOMINATOR_BELOW_8 = (  # monic
    8.16496634205391016773e0, 7.30828822505564552187e0, 1.86792257950184183883e0, 1.78792052963149907262e-1,
    7.01710668322789753610e-3, 1.10034357153915731354e-4, 5.48900252756255700982e-7,
)
_F_NUMERATOR_FROM_8 = (
    4.55880873470465315206e-1, 7.13715274100146711374e-1, 1.60300158222319456320e-1, 1.16064229408124407915e-2,
    3.49556442447859055605e-4, 4.86215430826454749482e-6, 3.20092790091004902806e-8, 9.41779576128512936592e-11,
    9.70507110881952024631e-14,
)
_F_DENOMINATOR_FROM_8 = (  # monic
    9.17463611873684053703e-1, 1.78685545332074536321e-1, 1.22253594771971293032e-2, 3.58696481881851580297e-4,
    4.92435064317881464393e-6, 3.21956939101046018377e-8, 9.43720590350276732376e-11, 9.70507110881952025725e-14,
)
_G_NUMERATOR_BELOW_8 = (
    8.71001698973114191777e-2, 6.11379109952219284151e-1, 3.97180296392337498885e-1, 7.48527737628469092119e-2,
    5.38868681462177273157e-3, 1.61999794598934024525e-4, 1.97963874140963632189e-6, 7.82579040744090311069e-9,
)
_G_DENOMINATOR_BELOW_8 = (  # monic
    1.64402202413355338886e0, 6.66296701268987968381e-1, 9.88771761277688796203e-2, 6.22396345441768420760e-3,
    1.73221081474177119497e-4, 2.02659182086343991969e-6, 7.82579218933534490868e-9,
)
_G_NUMERATOR_FROM_8 = (
    6.97359953443276214934e-1, 3.30410979305632063225e-1, 3.84878767649974295920e-2, 1.71718239052347903558e-3,
    3.48941165502279436777e-5, 3.47131167084116673800e-7, 1.70404452782044526189e-9, 3.85945925430276600453e-12,
    3.14040098946363334640e-15,
)
_G_DENOMINATOR_FROM_8 = (  # monic
    1.68548898811011640017e0, 4.87852258695304967486e-1, 4.67913194259625806320e-2, 1.90284426674399523638e-3,
    3.68475504442561108162e-5, 3.57043223443740838771e-7, 1.72693748966316146736e-9, 3.87830166023954706752e-12,
    3.14040098946363335242e-15,
)
# fmt: on


@numba.njit
def sine_integral_minus_half_pi(x: float) -> float:
    """Return ``Si(x) - pi/2`` without cancellation: 0 at infinity, ``-pi`` at minus infinity, and NaN for NaN.

    The value is within 6 ulps, except next to the 7th and later zeros, where its error is below ``1e-15/x``.
    """
    if abs(x) < 1.0:
        x_squared = x * x
        si = x * evaluate_polynomial(x_squared, _SI_NUMERATOR) / evaluate_polynomial(x_squared, _SI_DENOMINATOR)
        return (si - _HALF_PI.hi) - _HALF_PI.lo
    elif x < 0.0:
        # Si is odd, so Si(x) - pi/2 = -(Si(-x) - pi/2) - pi
        return -_sine_integral_minus_half_pi_from_1(-x) - math.pi
    else:
        return _sine_integral_minus_half_pi_from_1(x)


@numba.njit
def cosine_integral(x: float) -> float:
    """Return the cosine integral ``Ci(x)``: minus infinity at 0, 0 at infinity, and NaN for ``x < 0`` and for NaN.

    The value is within 6 ulps, except next to the 7th and later zeros, where its error is below ``1e-15/x``.
    """
    i_segment = _find_taylor_segment(x, CI_SEGMENTS)
    if i_segment >= 0:
        return _evaluate_taylor_segment(x, CI_SEGMENTS[i_segment])
    elif x == math.inf:
        return 0.0
    elif x > 4.0:
        f, g = _auxiliary_functions_f_and_g(x)
        return f * math.sin(x) - g * math.cos(x)
    elif x > 0.0:
        x_squared = x * x
        ratio = evaluate_polynomial(x_squared, _CI_NUMERATOR) / evaluate_polynomial(x_squared, _CI_DENOMINATOR)
        return _EULER_MASCHERONI + math.log(x) + x_squared * ratio
    elif x == 0.0:
        return -math.inf
    else:
        return math.nan


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _sine_integral_minus_half_pi_from_1(x: float) -> float:
    """Return ``Si(x) - pi/2`` for ``x >= 1``, and NaN for NaN."""
    i_segment = _find_taylor_segment(x, SI_MINUS_HALF_PI_SEGMENTS)
    if i_segment >= 0:
        return _evaluate_taylor_segment(x, SI_MINUS_HALF_PI_SEGMENTS[i_segment])
    elif x == math.inf:
        return 0.0
    else:
        f, g = _auxiliary_functions_f_and_g(x)
        return -(f * math.cos(x) + g * math.sin(x))


@numba.njit
def _auxiliary_functions_f_and_g(x: float) -> tuple[float, float]:
    """Return the auxiliary functions ``f(x)`` and ``g(x)`` of the module docstring, for ``x > 4``.

    For a large ``x``, ``f(x)`` is about ``1/x`` and ``g(x)`` about ``1/x^2``.
    """
    w = 1.0 / (x * x)
    if x < 8.0:
        f = evaluate_polynomial(w, _F_NUMERATOR_BELOW_8) / (x * evaluate_monic_polynomial(w, _F_DENOMINATOR_BELOW_8))
        g = w * evaluate_polynomial(w, _G_NUMERATOR_BELOW_8) / evaluate_monic_polynomial(w, _G_DENOMINATOR_BELOW_8)
    else:
        f = evaluate_polynomial(w, _F_NUMERATOR_FROM_8) / (x * evaluate_monic_polynomial(w, _F_DENOMINATOR_FROM_8))
        g = w * evaluate_polynomial(w, _G_NUMERATOR_FROM_8) / evaluate_monic_polynomial(w, _G_DENOMINATOR_FROM_8)
    return f, g


@numba.njit
def _find_taylor_segment(x: float, segments: tuple[TaylorSegment, ...]) -> int:
    """Return the index of the first segment that holds ``x``, or -1 if none does."""
    for i, segment in enumerate(segments):
        if segment.lower <= x <= segment.upper:
            return i
    return -1


@numba.njit
def _evaluate_taylor_segment(x: float, segment: TaylorSegment) -> float:
    """Return the Taylor series of `segment` at ``x``.

    Next to the segment's center, the subtraction of ``center.hi`` is exact, so the offset from the center keeps its
    relative accuracy.
    """
    offset = (x - segment.center.hi) - segment.center.lo
    return evaluate_polynomial_in_ascending_powers(offset, segment.coefficients)
