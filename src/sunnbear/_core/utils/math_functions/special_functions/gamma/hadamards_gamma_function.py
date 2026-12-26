"""This module holds Hadamard's gamma function, a function without poles that interpolates the factorials.

Hadamard's gamma function ``H(x)`` is ``(n - 1)!`` at each integer ``n`` above 0, as ``Gamma(x)`` is. ``H(x)`` is
positive for every ``x``.
"""

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    dd_add_float,
    dd_div,
    dd_mul,
    dd_mul_float,
    dd_sin_pi,
    dd_sub,
)

from .gamma_and_digamma import dd_digamma, dd_gamma_function, dd_reciprocal_gamma

# From `_GAMMA_FORM_MIN_X` on, `dd_hadamards_gamma_function` computes ``H(x)`` as a multiple of ``Gamma(x)``; below it,
# as a multiple of ``1/Gamma(1 - x)``.
_GAMMA_FORM_MIN_X = 0.5


@numba.njit
def dd_hadamards_gamma_function(x: DoubleDouble) -> DoubleDouble:
    """Return Hadamard's gamma function ``H(x)`` as a double-double, for an `x` up to 171.

    The relative error is below 1e-20 as long as ``H(x)`` is above 1e-300. A smaller result loses digits, and is 0 below
    about -177, where ``H(x)`` underflows float64.

    With ``beta(y) = (psi((y + 1)/2) - psi(y/2))/2``, which is positive for ``y > 0``, ``H(x)`` is:

    - ``Gamma(x)*(1 - sin(pi*x)*beta(x)/pi)`` from 1/2 on, where the factor in parentheses is at least 1/2;
    - ``beta(1 - x)/Gamma(1 - x)`` below 1/2. The form with ``Gamma(x)`` would lose precision there: its factor in
      parentheses is 0 at each pole of ``Gamma``, and its 2 terms nearly cancel next to the pole.
    """
    if x.hi >= _GAMMA_FORM_MIN_X:
        sine_term = dd_div(dd_mul(dd_sin_pi(x), _nielsen_beta(x)), DD_PI)
        return dd_mul(dd_gamma_function(x), dd_sub(DoubleDouble(1.0, 0.0), sine_term))
    else:
        one_minus_x = dd_sub(DoubleDouble(1.0, 0.0), x)
        return dd_mul(_nielsen_beta(one_minus_x), dd_reciprocal_gamma(one_minus_x))


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _nielsen_beta(y: DoubleDouble) -> DoubleDouble:
    """Return Nielsen's beta function ``beta(y) = (psi((y + 1)/2) - psi(y/2))/2``, for ``y > 0``."""
    half_y = dd_mul_float(y, 0.5)
    return dd_mul_float(dd_sub(dd_digamma(dd_add_float(half_y, 0.5)), dd_digamma(half_y)), 0.5)
