"""This module holds the Hardy Z function for ``t`` from 0 to 50, from an Euler-Maclaurin sum of the zeta function."""

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble, dd_add_float, dd_mul
from sunnbear._core.utils.math_functions.special_functions.gamma.bernoulli_numbers import BERNOULLI_NUMBERS_B2_B4_TO_B30

from .cosine_and_sine import cosine_and_sine
from .logarithms_of_integers import dd_log_of_integer
from .riemann_siegel_theta import LOWEST_T_OF_THETA_SERIES, riemann_siegel_theta_and_remainder

# The Bernoulli terms are the terms of the sum over j in the docstring of `_zeta_on_critical_line`. The tuple holds
# their factors B_2j/(2j)!, with B_2j a Bernoulli number. These terms leave a remainder below 1e-18 for t up to 50.
_BERNOULLI_TERM_FACTORS = tuple(
    float(b / math.factorial(2 * j)) for j, b in enumerate(BERNOULLI_NUMBERS_B2_B4_TO_B30[:12], start=1)
)


@numba.njit
def hardy_z_by_euler_maclaurin(t: DoubleDouble) -> float:
    """Return ``Z(t)`` for ``t`` from 0 to 50, with an absolute error of at most about 3e-15.

    - Below 14, where the series of ``theta`` is not accurate enough, ``Z(t)`` is ``-|zeta(1/2 + i*t)|``, because
      ``Z(0)`` is negative and the first root of ``Z`` lies at 14.13.
    - From 14 on, ``Z(t)`` is the real part of ``exp(i*theta(t))*zeta(1/2 + i*t)``, whose imaginary part is 0.
    """
    zeta = _zeta_on_critical_line(t)
    if t.hi < LOWEST_T_OF_THETA_SERIES:
        return -abs(zeta)
    else:
        theta, _ = riemann_siegel_theta_and_remainder(t)
        cosine, sine = cosine_and_sine(theta)
        return cosine * zeta.real - sine * zeta.imag


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _zeta_on_critical_line(t: DoubleDouble) -> complex:
    """Return ``zeta(s)`` at ``s = 1/2 + i*t`` for ``t`` from 0 to 50, from its Euler-Maclaurin sum (DLMF 25.2.9).

    The sum adds the terms ``n^-s`` for ``n`` below ``N``, and expands the rest at ``N``: ``N^(1 - s)/(s - 1) + N^-s/2 +
    sum over j of B_2j/(2j)!*(s)_(2j - 1)*N^(1 - s - 2j)``, with ``(s)_m = s*(s + 1)*...*(s + m - 1)``.

    ``N = (t + 40)/2`` makes each Bernoulli term at most about 1/20 of the one before it.
    """
    first_expanded_n = int(0.5 * (t.hi + 40.0))

    # --- the expansion at N, divided by N^-s ----
    s = complex(0.5, t.hi)
    rest = first_expanded_n / (s - 1.0) + 0.5
    term = s / first_expanded_n
    for j, factor in enumerate(_BERNOULLI_TERM_FACTORS):
        rest += factor * term
        term *= (s + 2.0 * j + 1.0) * (s + 2.0 * j + 2.0) / (first_expanded_n * first_expanded_n)

    # --- the terms n^-s, compensated ------------
    power = _reciprocal_power_on_critical_line(first_expanded_n, t)
    rest *= power
    real_part = DoubleDouble(rest.real, 0.0)
    imaginary_part = DoubleDouble(rest.imag, 0.0)
    for n in range(first_expanded_n - 1, 0, -1):
        power = _reciprocal_power_on_critical_line(n, t)
        real_part = dd_add_float(real_part, power.real)
        imaginary_part = dd_add_float(imaginary_part, power.imag)
    return complex(real_part.hi, imaginary_part.hi)


@numba.njit
def _reciprocal_power_on_critical_line(n: int, t: DoubleDouble) -> complex:
    """Return ``n^-(1/2 + i*t) = (cos(t*ln(n)) - i*sin(t*ln(n)))/sqrt(n)``."""
    cosine, sine = cosine_and_sine(dd_mul(t, dd_log_of_integer(n)))
    sqrt_n = math.sqrt(float(n))
    return complex(cosine / sqrt_n, -sine / sqrt_n)
