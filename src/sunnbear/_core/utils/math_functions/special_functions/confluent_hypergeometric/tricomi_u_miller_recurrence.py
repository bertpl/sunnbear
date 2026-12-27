"""This module holds Tricomi's function ``U(a, b, x)`` for a moderate ``x``, by Miller's backward recurrence in ``a``.

``U(a + n, b, x)`` falls faster than every other solution of its recurrence in ``n``, so a recurrence that runs down
from a high ``n`` gives values proportional to it. Their common factor follows in 1 of 2 ways:

- **Temme's sum,** for ``a <= 0``: a weighted sum of all ``U(a + n, b, x)`` is ``x^(-a)``. Its terms cancel as ``x``
  falls, so it serves only where ``x`` is not small;
- **a Wronskian,** for ``a > 0``, where Temme's sum converges too slowly: the Wronskian of ``M`` and ``U`` gives ``U``
  from the ratio ``U(a + 1, b, x)/U(a, b, x)``.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/13).

References:
    - Temme, N. M. (1983). The Numerical Computation of the Confluent Hypergeometric Function U(a, b, z). Numerische
      Mathematik, 41(1), 63-82. https://doi.org/10.1007/BF01396306
"""

import numba

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_log,
    dd_mul,
    dd_mul_float,
    dd_power,
    dd_sub,
    dd_times_exp,
)
from sunnbear._core.utils.math_functions.special_functions.gamma import dd_reciprocal_gamma

from .series import kummer_m_power_series

_ONE = DoubleDouble(1.0, 0.0)

# The error of starting the recurrence at n falls as exp(-4*sqrt(n*x)), and the terms of Temme's sum as
# exp(-2*sqrt(n*x)). At n = `_..._START_TIMES_X`/x, these factors are about 2.7e-25 and 4.2e-18. They hold for a large n
# only, so the recurrence starts `_EXTRA_STEPS` higher.
_WRONSKIAN_START_TIMES_X = 200.0
_TEMME_SUM_START_TIMES_X = 400.0
_EXTRA_STEPS = 30
_LARGEST_VALUE = 1e250
_RESCALING = 2.0**-830


@numba.njit
def tricomi_u_by_miller_and_temme_sum(a: DoubleDouble, b: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``U(a, b, x)`` for ``a <= 0``, ``b >= 1`` and a moderate ``x > 0``.

    The values ``v_n = (a)_n*(a - b + 1)_n/n!*U(a + n, b, x)`` have the sum ``x^(-a)`` (Temme 1983), so ``U(a, b, x)``
    is ``v_0*x^(-a)`` over the sum. `a` may not be 0, -1, -2, ...
    """
    start = int(_TEMME_SUM_START_TIMES_X / x.hi) + _EXTRA_STEPS
    v_0, _, total = _miller_recurrence_in_a(a, b, x, start)
    return dd_mul(dd_div(v_0, total), dd_power(x, DoubleDouble(-a.hi, -a.lo)))


@numba.njit
def tricomi_u_by_miller_and_wronskian(a: DoubleDouble, b: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``U(a, b, x)`` for ``a > 0``, ``b >= 1`` and a moderate ``x > 0``.

    The Wronskian of ``M`` and ``U`` (DLMF 13.2.34), with both derivatives written in terms of the function at ``a``
    and ``a + 1`` (DLMF 13.3.17 and 13.3.24 for ``n = 1``), gives with ``r = U(a + 1, b, x)/U(a, b, x)``

        U(a, b, x) = Gamma(b)*x^(1 - b)*exp(x)/(Gamma(a + 1)*(M(a + 1, b, x) - (a - b + 1)*r*M(a, b, x)))

    ``a - b + 1`` may not be 0, -1, -2, ...
    """
    start = int(_WRONSKIAN_START_TIMES_X / x.hi) + _EXTRA_STEPS
    v_0, v_1, _ = _miller_recurrence_in_a(a, b, x, start)
    a_plus_1 = dd_add_float(a, 1.0)
    weighted_r = dd_div(dd_div(v_1, v_0), a)  # (a - b + 1)*r
    denominator = dd_sub(kummer_m_power_series(a_plus_1, b, x), dd_mul(weighted_r, kummer_m_power_series(a, b, x)))
    ratio_of_gammas = dd_div(dd_reciprocal_gamma(a_plus_1), dd_reciprocal_gamma(b))
    exponent = dd_add(dd_mul(dd_sub(_ONE, b), dd_log(x)), x)
    return dd_div(dd_times_exp(ratio_of_gammas, exponent), denominator)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _miller_recurrence_in_a(
    a: DoubleDouble, b: DoubleDouble, x: DoubleDouble, start: int
) -> tuple[DoubleDouble, DoubleDouble, DoubleDouble]:
    """Return ``v_0``, ``v_1`` and the sum of all ``v_n``, up to a common factor.

    With ``v_n = (a)_n*(a - b + 1)_n/n!*U(a + n, b, x)``, DLMF 13.3.7 becomes

        (a + n - 1)*(a - b + n)*v_(n-1) = n*((2*a - b + x + 2*n)*v_n - (n + 1)*v_(n+1))

    The recurrence runs from ``v_(start+1) = 0`` and ``v_start = 1`` down to ``v_0``. Next to a zero of ``U``, its last
    step cancels, and double-double arithmetic keeps the relative accuracy of ``v_0``. Neither `a` nor ``a - b + 1`` may
    be 0, -1, -2, ...

    Whenever the sum exceeds `_LARGEST_VALUE`, every value is scaled by `_RESCALING`.
    """
    a_minus_b = dd_sub(a, b)
    linear_term = dd_add(dd_add(a, a_minus_b), x)
    v_next = DoubleDouble(0.0, 0.0)
    v = _ONE
    total = _ONE
    for n in range(start, 0, -1):
        step = dd_sub(dd_mul(dd_add_float(linear_term, 2.0 * n), v), dd_mul_float(v_next, n + 1.0))
        divisor = dd_mul(dd_add_float(a, n - 1.0), dd_add_float(a_minus_b, float(n)))
        v_next, v = v, dd_div(dd_mul_float(step, float(n)), divisor)
        total = dd_add(total, v)
        if abs(total.hi) > _LARGEST_VALUE:
            v_next = dd_mul_float(v_next, _RESCALING)
            v = dd_mul_float(v, _RESCALING)
            total = dd_mul_float(total, _RESCALING)
    return v, v_next, total
