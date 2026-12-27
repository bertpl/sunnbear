"""This module holds Kummer's confluent hypergeometric function of the 1st kind, ``M(a, b, x)``, also called 1F1.

`dd_kummer_m` computes ``M(a, b, x)`` in 1 of 2 regimes:

- **power series,** for ``|x| <= 25``, and beyond where the expansion below is not accurate enough. For ``x < 0``,
  Kummer's transformation ``M(a, b, x) = exp(x)*M(b - a, b, -x)`` (DLMF 13.2.39) replaces a series whose terms alternate
  without end by one whose terms alternate at most at its start;
- **expansion for a large argument** (DLMF 13.7.2), otherwise.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/13).
"""

import math

import numba

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add,
    dd_div,
    dd_log,
    dd_mul,
    dd_sub,
    dd_times_exp,
)
from sunnbear._core.utils.math_functions.special_functions.gamma import dd_reciprocal_gamma

from .series import hypergeometric_2f0_series, is_nonpositive_integer, kummer_m_power_series

_ONE = DoubleDouble(1.0, 0.0)

# Up to `_EXPANSION_MIN_ABS_X`, the smallest term of the divergent series is too large for most parameters, and the
# power series needs at most about 120 terms.
_EXPANSION_MIN_ABS_X = 25.0
# The largest ratio of the part that the expansion leaves out to the part that it keeps. It lies below the tolerance of
# the divergent series, because the part left out contains a series of its own, which can exceed 1 and is not computed.
_LARGEST_OMITTED_RATIO = 2.0**-64


@numba.njit
def dd_kummer_m(a: DoubleDouble, b: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return Kummer's function ``M(a, b, x)`` for ``b > 0``; not finite where it overflows float64.

    For `a` from -25 to 20, `b` from 1/4 to 20 and `x` from -2^41 to 700, the relative error is below 1e-17, except next
    to a zero of ``M``: there, the error is at most that of a relative change of `x` by 1e-19.
    """
    if abs(x.hi) > _EXPANSION_MIN_ABS_X:
        has_converged, value = _kummer_m_by_large_argument_expansion(a, b, x)
        if has_converged:
            return value
    if x.hi >= 0.0:
        return kummer_m_power_series(a, b, x)
    else:
        return dd_times_exp(kummer_m_power_series(dd_sub(b, a), b, DoubleDouble(-x.hi, -x.lo)), x)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _kummer_m_by_large_argument_expansion(
    a: DoubleDouble, b: DoubleDouble, x: DoubleDouble
) -> tuple[bool, DoubleDouble]:
    """Return whether the expansion of ``M(a, b, x)`` for a large ``|x|`` is accurate, and its value.

    The expansion (DLMF 13.7.2) has 2 parts, 1 that grows with ``exp(x)`` and 1 that does not. The value is the dominant
    part, with ``t = |x|``:

        x > 0:  Gamma(b)/Gamma(a)*exp(t)*t^(a - b)*2F0(b - a, 1 - a; ; 1/t)
        x < 0:  Gamma(b)/Gamma(b - a)*t^(-a)*2F0(a, a - b + 1; ; 1/t)

    Both are ``Gamma(b)/Gamma(q)*t^(-p)*2F0(p, 1 - q; ; 1/t)``, the first times ``exp(t)``. In the same units, the
    other part is about ``Gamma(b)/Gamma(p)*exp(-t)*t^(-q)``. The expansion is accurate where the other part is small
    enough to leave out, and the series converges far enough. It does not hold where ``1/Gamma(q)`` is 0, because the
    dominant part then vanishes.
    """
    b_minus_a = dd_sub(b, a)
    if x.hi > 0.0:
        t, p, q = x, b_minus_a, a
    else:
        t, p, q = DoubleDouble(-x.hi, -x.lo), a, b_minus_a
    if is_nonpositive_integer(q):
        return False, _ONE
    # --- the dominant part, apart from Gamma(b), t^(-p) and exp(t)
    has_converged, series = hypergeometric_2f0_series(p, dd_sub(_ONE, q), dd_div(_ONE, t))
    dominant_part = dd_mul(dd_reciprocal_gamma(q), series)
    # --- the other part, in the same units ------
    omitted_part = math.exp((p.hi - q.hi) * math.log(t.hi) - t.hi) * dd_reciprocal_gamma(p).hi
    if not has_converged or abs(omitted_part) > _LARGEST_OMITTED_RATIO * abs(dominant_part.hi):
        return False, _ONE
    # --- the factors left out so far ------------
    exponent = dd_mul(dd_log(t), DoubleDouble(-p.hi, -p.lo))
    if x.hi > 0.0:
        exponent = dd_add(exponent, t)
    return True, dd_times_exp(dd_div(dominant_part, dd_reciprocal_gamma(b)), exponent)
