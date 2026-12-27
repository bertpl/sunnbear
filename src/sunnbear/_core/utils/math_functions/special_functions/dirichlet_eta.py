"""This module holds the difference of 2 values of the Dirichlet eta function on the real line.

``eta(x) = 1 - 2^-x + 3^-x - 4^-x + ... = (1 - 2^(1 - x))*zeta(x)``, continued to the whole real line.

The function has no pole: the factor ``1 - 2^(1 - x)`` is 0 at the pole of ``zeta``, where ``eta(1) = ln(2)``. Its roots
on the real line are the negative even integers, and it approaches 1 as ``1 - 2^-x`` for a large ``x``.

`dirichlet_eta_difference` computes ``eta(r + offset) - eta(r)`` in 1 of these ways, with ``s = r + offset``:

- **where r is a negative even integer,** ``eta(r)`` is 0, so the difference is ``eta(s)``, from the product
  ``(1 - 2^(1 - s))*zeta(s)``;
- **for r and s from 0 on, and for any other r above -4 where s is close to r,** the difference comes from Borwein's
  alternating sum ``eta(s) = w_1 - w_2*2^-s + w_3*3^-s - ... - w_28*28^-s``;
- **elsewhere,** the 2 values from the product are subtracted. The product is accurate to a few ulps, while the terms of
  the sum grow with ``-s`` for a negative ``s``, and cancel.

The alternating sum's value at ``r`` is subtracted term by term, in a form proportional to ``offset``, so the difference
keeps its relative accuracy next to ``offset = 0``, also on the near-flat approach of ``eta`` to 1 for a large ``x``.

Sources: the sum and its weights are Algorithm 2 of P. Borwein, "An efficient algorithm for the Riemann zeta function",
in M. A. Théra (ed.), Constructive, Experimental, and Nonlinear Analysis, CMS Conference Proceedings 27 (2000), pages
29-34. The product is formula 25.2.3 of the NIST Digital Library of Mathematical Functions (DLMF,
https://dlmf.nist.gov/25.2).
"""

import itertools
import math
from fractions import Fraction

import numba

from sunnbear._core.utils.double_double import two_sum

from .reciprocal_power_difference import reciprocal_power_difference
from .zeta import riemann_zeta_of_double_double

_LN_2 = 0.6931471805599453

# Where r or s = r + offset is below 0, the difference of 2 values of the product is more accurate than the alternating
# sum, unless ``|offset|`` is below about
# `_HIGHEST_ABS_OFFSET_OF_ALTERNATING_SUM_FOR_NEGATIVE_R_OR_S`.
_HIGHEST_ABS_OFFSET_OF_ALTERNATING_SUM_FOR_NEGATIVE_R_OR_S = 2.0**-10
# The relative error of the sum grows fast as r falls, so the module uses the sum only for r above
# `_LOWEST_R_OF_ALTERNATING_SUM`.
_LOWEST_R_OF_ALTERNATING_SUM = -4.0

# Borwein's sum with n terms adds w_k*(-1)^(k-1)*k^-s for k from 1 to n, with the weights w_k = 1 - d_(k-1)/d_n and
# d_k = n * (sum over i from 0 to k of (n + i - 1)!*4^i/((n - i)!*(2*i)!)). `_SIGNED_WEIGHTS` holds (-1)^(k-1)*w_k, each
# rounded from its exact fraction.
#
# With fewer terms, the truncation error of the sum exceeds its rounding error for s below about -3; with more terms,
# the rounding error grows.
_N_TERMS = 28
_PARTIAL_SUMS_D = tuple(
    itertools.accumulate(
        Fraction(
            _N_TERMS * math.factorial(_N_TERMS + i - 1) * 4**i, math.factorial(_N_TERMS - i) * math.factorial(2 * i)
        )
        for i in range(_N_TERMS + 1)
    )
)
_SIGNED_WEIGHTS = tuple(
    float((-1) ** j * (1 - _PARTIAL_SUMS_D[j] / _PARTIAL_SUMS_D[_N_TERMS])) for j in range(_N_TERMS)
)


@numba.njit
def dirichlet_eta_difference(offset: float, r: float) -> float:
    """Return ``eta(r + offset) - eta(r)``, with a relative error that depends on ``r``.

    The relative error is:

    - at a negative even integer, where ``eta(r)`` is 0, it is within 6 ulps;
    - where ``r`` and ``r + offset`` are at least 0, it is about 1e-14, also where both values are close to 1;
    - for any other ``r`` above -4, it depends on ``offset`` too:
      - for ``|offset|`` from 2^-10 on, it is about 1e-12;
      - for a smaller ``|offset|``, it grows from about 1e-13 for ``r`` next to 0 to about 1e-9 for ``r`` next to -4;
      - next to -3.04, the minimum of ``eta`` between -4 and -2, it is larger, because the difference is close to 0
        there;
    - for any other ``r``, the difference loses its relative accuracy next to ``offset = 0``.

    The result is infinite where ``eta`` overflows float64, for ``r + offset`` below about -219. It is NaN where ``r``
    or ``offset`` is NaN, and where ``r + offset`` is an even integer from -1024 down, although ``eta`` is 0 there.
    """
    if r < 0.0 and r % 2.0 == 0.0:
        return _dirichlet_eta_of_sum_by_product(offset, r)
    elif min(r, r + offset) >= 0.0 or (
        r > _LOWEST_R_OF_ALTERNATING_SUM and abs(offset) < _HIGHEST_ABS_OFFSET_OF_ALTERNATING_SUM_FOR_NEGATIVE_R_OR_S
    ):
        return _dirichlet_eta_difference_by_alternating_sum(offset, r)
    else:
        return _dirichlet_eta_of_sum_by_product(offset, r) - _dirichlet_eta_of_sum_by_product(0.0, r)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _dirichlet_eta_of_sum_by_product(offset: float, r: float) -> float:
    """Return ``eta(r + offset) = (1 - 2^(1 - s))*zeta(s)``, with ``s = r + offset`` held without rounding.

    With ``r`` a negative even integer, the result keeps its relative accuracy also where ``r + offset`` lies closer to
    that root of ``eta`` than the spacing of the floats there. At ``s = 1``, where the product would be 0 times
    infinity, the result is ``ln(2)``.
    """
    s = two_sum(r, offset)
    if s.hi == 1.0:
        return _LN_2
    elif s.hi < 0.0:
        # `math.pow` keeps the relative accuracy of 2^-s; expm1((1 - s)*ln(2)) would lose digits, because the rounding
        # error of its argument grows with 1 - s
        power = math.pow(2.0, -s.hi) * (1.0 - s.lo * _LN_2)
        return (1.0 - 2.0 * power) * riemann_zeta_of_double_double(s)
    else:
        return -math.expm1((1.0 - s.hi) * _LN_2) * riemann_zeta_of_double_double(s)


@numba.njit
def _dirichlet_eta_difference_by_alternating_sum(offset: float, r: float) -> float:
    """Return ``eta(r + offset) - eta(r)`` term by term in Borwein's alternating sum.

    The term ``w_1``, which does not depend on the argument, drops out. For a positive argument, the terms are added
    from the smallest to the largest.
    """
    total = 0.0
    for k in range(_N_TERMS, 1, -1):
        total += _SIGNED_WEIGHTS[k - 1] * reciprocal_power_difference(float(k), offset, r)
    return total
