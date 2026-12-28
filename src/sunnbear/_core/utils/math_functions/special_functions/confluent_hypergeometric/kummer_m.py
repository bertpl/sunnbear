"""This module holds Kummer's confluent hypergeometric function of the 1st kind, ``M(a, b, x)``, also called 1F1.

`dd_kummer_m` computes ``M(a, b, x)`` in 1 of 2 regimes:

- **power series,** for ``|x| <= 25``, and for a larger ``|x|`` where the expansion below is not accurate enough. For
  ``x < 0``, Kummer's transformation ``M(a, b, x) = exp(x)*M(b - a, b, -x)`` (DLMF 13.2.39) replaces a series whose
  terms alternate without end by one whose terms alternate at most at its start;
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

from .helpers import is_nonpositive_integer
from .series import hypergeometric_2f0_series, kummer_m_power_series

_ONE = DoubleDouble(1.0, 0.0)

# Up to `_EXPANSION_MIN_ABS_X`, the smallest term of the expansion's series, which diverges, is too large for most
# parameters, and the power series needs at most about 120 terms.
_EXPANSION_MIN_ABS_X = 25.0
# The expansion has 2 parts, of which the code returns only the dominant one. `_LARGEST_OMITTED_TO_DOMINANT_RATIO` is
# the largest allowed ratio of the omitted part to the dominant part. It lies below `_2F0_TOLERANCE`, the tolerance of
# the divergent series in the module `series`, because the omitted part contains a series of its own, which can exceed 1
# and is not computed.
_LARGEST_OMITTED_TO_DOMINANT_RATIO = 2.0**-64


@numba.njit
def dd_kummer_m(a: DoubleDouble, b: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return Kummer's function ``M(a, b, x)`` for ``b > 0``; not finite where it overflows float64.

    For `a` from -25 to 30, `b` from 1e-12 to 20 and `x` from -2^41 to 700, the relative error is below 1e-17, except
    next to a zero of ``M``: there, the error is at most the effect on ``M`` of a relative change of 1e-19 in `x`.

    For `a` from -30 to -25, the terms of the power series cancel more. The relative error is then below 1e-15, and next
    to a zero, the error is at most the effect on ``M`` of a relative change of 1e-16 in `x`, about the spacing of
    float64.
    """
    if abs(x.hi) > _EXPANSION_MIN_ABS_X:
        is_accurate, value = _kummer_m_by_large_argument_expansion(a, b, x)
        if is_accurate:
            return value
    if x.hi >= 0.0:
        return kummer_m_power_series(a, b, x)
    else:
        # Kummer's transformation M(a, b, x) = exp(x)*M(b - a, b, -x), DLMF 13.2.39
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

    Both are ``Gamma(b)/Gamma(q)*t^(-p)*2F0(p, 1 - q; ; 1/t)``, with ``p = b - a`` and ``q = a`` for ``x > 0``, and
    ``p = a`` and ``q = b - a`` for ``x < 0``. For ``x > 0``, the dominant part has the further factor ``exp(t)``.

    The other part is about ``Gamma(b)/Gamma(p)*t^(-q)`` for ``x > 0``, and ``exp(-t)`` times that for ``x < 0``. The
    code leaves the factor ``exp(t)`` out of the dominant part for ``x > 0``, and therefore divides the other part by
    ``exp(t)`` too. In both cases, it then compares the dominant part with ``Gamma(b)/Gamma(p)*exp(-t)*t^(-q)``.

    The expansion is accurate where the other part is small enough to leave out, and the terms of its divergent series
    become small enough before they start to grow. Elsewhere, the returned value has no meaning. The expansion does not
    hold where ``1/Gamma(q)`` is 0, because the dominant part then vanishes.
    """
    b_minus_a = dd_sub(b, a)
    if x.hi > 0.0:
        t, p, q = x, b_minus_a, a
    else:
        t, p, q = DoubleDouble(-x.hi, -x.lo), a, b_minus_a
    if is_nonpositive_integer(q):
        return False, _ONE
    # --- the dominant part ----------------------
    # the factors Gamma(b), t^(-p) and exp(t) follow below
    is_converged, series = hypergeometric_2f0_series(p, dd_sub(_ONE, q), dd_div(_ONE, t))
    scaled_dominant_part = dd_mul(dd_reciprocal_gamma(q), series)
    # --- the other part -------------------------
    # the factors left out of the dominant part are left out here too
    scaled_omitted_part = math.exp((p.hi - q.hi) * math.log(t.hi) - t.hi) * dd_reciprocal_gamma(p).hi
    if not is_converged or (
        abs(scaled_omitted_part) > _LARGEST_OMITTED_TO_DOMINANT_RATIO * abs(scaled_dominant_part.hi)
    ):
        return False, _ONE
    # --- the factors left out so far ------------
    exponent = dd_mul(dd_log(t), DoubleDouble(-p.hi, -p.lo))
    if x.hi > 0.0:
        exponent = dd_add(exponent, t)
    return True, dd_times_exp(dd_div(scaled_dominant_part, dd_reciprocal_gamma(b)), exponent)
