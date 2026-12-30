"""This module holds the Whittaker functions of the 1st and 2nd kind, ``M_(kappa,mu)(x)`` and ``W_(kappa,mu)(x)``.

Both are ``exp(-x/2)*x^(mu + 1/2)`` times a confluent hypergeometric function with the parameters ``mu - kappa + 1/2``
and ``1 + 2*mu``: Kummer's function ``M`` for the 1st kind (DLMF 13.14.2) and Tricomi's function ``U`` for the 2nd (DLMF
13.14.3).

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/13).
"""

import numba

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add_float,
    dd_log,
    dd_mul,
    dd_mul_float,
    dd_sub,
    dd_times_exp,
    two_sum,
)

from .kummer_m import dd_kummer_m
from .tricomi_u import dd_tricomi_u


@numba.njit
def dd_whittaker_m(kappa: float, mu: float, x: DoubleDouble) -> DoubleDouble:
    """Return the Whittaker function of the 1st kind ``M_(kappa,mu)(x)`` for ``mu >= 0`` and ``x > 0``.

    For `kappa` from 0 to 30, `mu` up to 10 and `x` from 2^-45 to 1024, the relative error is below 1e-17, except next
    to a zero: there, the error is at most the effect on the function of a relative change of 1e-19 in `x`.

    The result is not finite where its factor ``M(a, b, x)``, Kummer's function, overflows float64, which needs an `x`
    above about 710.
    """
    a, b = _confluent_hypergeometric_parameters(kappa, mu)
    return _times_whittaker_prefactor(dd_kummer_m(a, b, x), mu, x)


@numba.njit
def dd_whittaker_w(kappa: float, mu: float, x: DoubleDouble) -> DoubleDouble:
    """Return the Whittaker function of the 2nd kind ``W_(kappa,mu)(x)`` for ``mu >= 0`` and ``x > 0``.

    For `kappa` from 0 to 30, `mu` up to 10 and `x` from 2^-45 to 1200, the relative error is below 1e-17, except next
    to a zero: there, the error is at most the effect on the function of a relative change of 1e-20 in `x`.

    These errors hold for a ``2*mu`` that is a whole number, or lies at least 0.05 from the nearest whole number.
    Closer to a whole number, the error grows in proportion to 1 over the distance.
    """
    a, b = _confluent_hypergeometric_parameters(kappa, mu)
    return _times_whittaker_prefactor(dd_tricomi_u(a, b, x), mu, x)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _confluent_hypergeometric_parameters(kappa: float, mu: float) -> tuple[DoubleDouble, DoubleDouble]:
    """Return the parameters ``mu - kappa + 1/2`` and ``1 + 2*mu`` of the confluent hypergeometric functions."""
    return dd_add_float(two_sum(mu, 0.5), -kappa), two_sum(1.0, 2.0 * mu)


@numba.njit
def _times_whittaker_prefactor(value: DoubleDouble, mu: float, x: DoubleDouble) -> DoubleDouble:
    """Return ``value*exp(-x/2)*x^(mu + 1/2)``.

    The exponents ``-x/2`` and ``(mu + 1/2)*ln(x)`` are added before the exponential is computed, so that the result is
    0 for a huge `x`, where ``exp(-x/2)`` underflows and ``x^(mu + 1/2)`` can overflow.
    """
    exponent = dd_sub(dd_mul(two_sum(mu, 0.5), dd_log(x)), dd_mul_float(x, 0.5))
    return dd_times_exp(value, exponent)
