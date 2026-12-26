"""This module holds the Jacobi theta function ``theta_1(x, q)`` of the nome ``q``, a parameter between 0 and 1.

``theta_1`` is odd, and a shift of x by the half period ``pi`` changes only its sign, so its zeros are the multiples of
``pi``.

The module computes the offset of ``x`` from the nearest zero in double-double arithmetic, so that the function keeps
its relative accuracy next to a zero, also for an ``x`` many periods away from 0. From the offset's absolute value
``s``, the module then computes ``theta_1(s, q)`` in 1 of 2 ways:

- for a small ``q``, from the Fourier series of DLMF 20.2.1, whose terms fall as ``q^(k*(k + 1))``;
- for a larger ``q``, from the sum of Gaussian functions that Jacobi's imaginary transformation gives (DLMF 20.7.30).
  The Fourier series would need many terms there, and these terms would cancel: at ``q = 0.99``, their sum next to a
  zero is only about 10^-106 times the size of the largest term.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/20).
"""

import math

import numba

from sunnbear._core.utils.double_double import DD_PI

from .nearest_multiple import nearest_multiple_index_and_offset

# This is exp(-pi), the q at which the Fourier series and the sum of Gaussian functions converge equally fast. Up to
# this q, `_N_TERMS_OF_FOURIER_SERIES` terms of the Fourier series leave an error below 1e-40.
_HIGHEST_Q_OF_FOURIER_SERIES = 0.04321391826377225
_N_TERMS_OF_FOURIER_SERIES = 5
# The function's accuracy is verified up to `_HIGHEST_Q` and `_HIGHEST_ABS_X`.
_HIGHEST_Q = 0.99
_HIGHEST_ABS_X = 1e12


@numba.njit
def jacobi_theta_1(x: float, q: float) -> float:
    """Return ``theta_1(x, q)`` for ``0 < q <= 0.99``, to a relative accuracy of 1e-12, also next to its zeros.

    ``theta_1(x, q) = 2*q^(1/4)*(sin(x) - q^2*sin(3*x) + q^6*sin(5*x) - ...)``, and ``q`` is the nome. The function
    returns NaN:

    - for ``q`` outside ``(0, 0.99]``;
    - for ``|x|`` above 1e12, where its accuracy is not verified;
    - when an argument is NaN.
    """
    if not (0.0 < q <= _HIGHEST_Q and abs(x) <= _HIGHEST_ABS_X):
        return math.nan
    n_half_periods, offset_from_zero = nearest_multiple_index_and_offset(x, DD_PI)
    offset = offset_from_zero.hi
    if q <= _HIGHEST_Q_OF_FOURIER_SERIES:
        abs_theta_1 = _theta_1_by_fourier_series(abs(offset), q)
    else:
        abs_theta_1 = _theta_1_by_gaussian_sum(abs(offset), q)
    # theta_1 is positive right of an even multiple of pi, and left of an odd one
    is_n_half_periods_odd = n_half_periods % 2.0 == 1.0
    if is_n_half_periods_odd == (offset < 0.0):
        return abs_theta_1
    else:
        return -abs_theta_1


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _theta_1_by_fourier_series(s: float, q: float) -> float:
    """Return ``theta_1(s, q)`` for ``0 <= s <= pi/2`` and ``q <= _HIGHEST_Q_OF_FOURIER_SERIES``, from DLMF 20.2.1."""
    total = 0.0
    # the loop runs from the last term to the first, as in Horner's scheme: the power of q in term k + 1 is q^(2*k + 2)
    # times the power of q in term k
    for k in range(_N_TERMS_OF_FOURIER_SERIES - 1, -1, -1):
        total = math.sin((2 * k + 1) * s) - q ** (2 * k + 2) * total
    return 2.0 * math.sqrt(math.sqrt(q)) * total


@numba.njit
def _theta_1_by_gaussian_sum(s: float, q: float) -> float:
    """Return ``theta_1(s, q)`` for ``0 <= s <= pi/2`` and ``q > _HIGHEST_Q_OF_FOURIER_SERIES``, as a sum of Gaussians.

    With ``L = -log(q)``, and with ``p_k = (k + 1/2)*pi`` as the location of peak ``k`` right of 0, the function is
    ``sqrt(pi/L)`` times the sum over ``k >= 0`` of ``(-1)^k*(exp(-(s - p_k)^2/L) - exp(-(s + p_k)^2/L))``.
    """
    minus_log_q = -math.log(q)
    total = 0.0
    term = math.inf
    k = 0
    # each term is smaller than the one before it, so the loop stops once a term is too small to change the sum
    while abs(term) > 1e-17 * abs(total):
        p_k = (k + 0.5) * math.pi
        # the term's 2 exponentials are combined with expm1, so that they don't cancel next to the zero at 0
        term = (1 - 2 * (k % 2)) * math.exp(-((s - p_k) ** 2) / minus_log_q) * -math.expm1(-4.0 * s * p_k / minus_log_q)
        total += term
        k += 1
    return math.sqrt(math.pi / minus_log_q) * total
