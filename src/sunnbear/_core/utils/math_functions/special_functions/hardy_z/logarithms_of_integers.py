"""This module holds ``ln(n)`` of an integer ``n``, as a double-double."""

import decimal
import math

import numba
import numpy as np

from sunnbear._core.utils.double_double import DoubleDouble, dd_log

_HIGHEST_TABULATED_N = 1024


def _compute_logarithms() -> np.ndarray:
    """Return an array whose row ``n`` holds ``ln(n)`` as the 2 parts of a double-double, for ``n`` from 1 on.

    `decimal` computes the logarithms of the primes at 40 digits, and the logarithm of any other number is the sum of
    those of 2 of its factors, because a sum takes far less time than a logarithm. Row 0 holds zeros.
    """
    with decimal.localcontext(prec=40):
        logarithms = [decimal.Decimal(0), decimal.Decimal(0)]
        for n in range(2, _HIGHEST_TABULATED_N + 1):
            lowest_factor = next((k for k in range(2, math.isqrt(n) + 1) if n % k == 0), n)
            if lowest_factor == n:
                logarithms.append(decimal.Decimal(n).ln())
            else:
                logarithms.append(logarithms[lowest_factor] + logarithms[n // lowest_factor])
        return np.array([(float(value), float(value - decimal.Decimal(float(value)))) for value in logarithms])


_LOGARITHMS = _compute_logarithms()


@numba.njit
def dd_log_of_integer(n: int) -> DoubleDouble:
    """Return ``ln(n)`` for an integer ``n >= 1``, from a table up to `_HIGHEST_TABULATED_N`, and from `dd_log` above.

    The table is there for speed, because a lookup takes far less time than `dd_log`.
    """
    if n <= _HIGHEST_TABULATED_N:
        return DoubleDouble(_LOGARITHMS[n, 0], _LOGARITHMS[n, 1])
    else:
        return dd_log(DoubleDouble(float(n), 0.0))
