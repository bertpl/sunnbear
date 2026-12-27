"""This module holds the 2 series of the confluent hypergeometric functions, both summed in double-double arithmetic.

- `kummer_m_power_series`: the power series of Kummer's function ``M(a, b, x)``, for a small or moderate ``x``;
- `hypergeometric_2f0_series`: the divergent series ``2F0(p, q; ; w)`` in the expansions for a large argument, where
  ``w`` is small.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/13).
"""

import math

import numba

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_div_float,
    dd_mul,
    dd_mul_float,
)

# The power series stops at a term below `POWER_SERIES_TOLERANCE` times the sum, which is below the precision of a
# double-double.
POWER_SERIES_TOLERANCE = 2.0**-108
# The power series needs about 1050 terms at x = 700 and 1350 at x = 1000. M(a, b, x) overflows float64 from an x
# between about 600 and 1150 on, depending on a and b.
_POWER_SERIES_MAX_N_TERMS = 4000
# The divergent series stops at a term below `_2F0_TOLERANCE` times the sum, far below the rounding error of a float64.
_2F0_TOLERANCE = 2.0**-60
_2F0_MAX_N_TERMS = 300


@numba.njit
def is_nonpositive_integer(value: DoubleDouble) -> bool:
    """Return whether `value` is exactly 0, -1, -2, ...: there, ``1/Gamma`` is 0, and a series in `value` ends."""
    return value.lo == 0.0 and value.hi <= 0.0 and value.hi == math.floor(value.hi)


@numba.njit
def kummer_m_power_series(a: DoubleDouble, b: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``M(a, b, x)`` as the sum over ``k >= 0`` of ``(a)_k*x^k/((b)_k*k!)`` (DLMF 13.2.2).

    The terms can cancel, such as next to a zero of ``M``; the sum keeps about 32 digits relative to its largest term.

    A `b` of 0, -1, -2, ... divides by 0. The result is NaN where a term overflows float64, and where the series has
    not converged after `_POWER_SERIES_MAX_N_TERMS` terms.
    """
    term = DoubleDouble(1.0, 0.0)
    total = term
    for k in range(_POWER_SERIES_MAX_N_TERMS):
        # --- the next term ----------------------
        numerator = dd_mul(dd_add_float(a, float(k)), x)
        denominator = dd_mul_float(dd_add_float(b, float(k)), k + 1.0)
        term = dd_mul(term, dd_div(numerator, denominator))
        total = dd_add(total, term)
        # --- the end of the series --------------
        # A small term ends the series only beyond k = -a, up to which the factors a + k are negative, and beyond
        # k = |x| - b, up to which the terms can grow. For a > 0, they can grow a little longer, but none of those terms
        # is small against the sum.
        is_past_growth = a.hi + k > 0.0 and b.hi + k > abs(x.hi)
        if term.hi == 0.0 or (is_past_growth and abs(term.hi) <= POWER_SERIES_TOLERANCE * abs(total.hi)):
            return total
    return DoubleDouble(math.nan, math.nan)


@numba.njit
def hypergeometric_2f0_series(p: DoubleDouble, q: DoubleDouble, w: DoubleDouble) -> tuple[bool, DoubleDouble]:
    """Return whether ``2F0(p, q; ; w)`` converges far enough, and its value: the sum of ``(p)_s*(q)_s*w^s/s!``.

    The series diverges, but for a small `w` its terms first shrink. The sum has converged far enough once a term is
    below `_2F0_TOLERANCE` times the sum. If the terms start to grow before that, the value has no meaning.

    The series ends where `p` or `q` is 0, -1, -2, ...
    """
    term = DoubleDouble(1.0, 0.0)
    total = term
    for s in range(_2F0_MAX_N_TERMS):
        ratio = dd_mul(dd_add_float(p, float(s)), dd_add_float(q, float(s)))
        ratio = dd_div_float(dd_mul(ratio, w), s + 1.0)
        # the 1st term can exceed 1 in a series whose later terms still shrink fast
        if s > 0 and abs(ratio.hi) >= 1.0:
            return False, total
        term = dd_mul(term, ratio)
        total = dd_add(total, term)
        if abs(term.hi) <= _2F0_TOLERANCE * abs(total.hi):
            return True, total
    return False, total
