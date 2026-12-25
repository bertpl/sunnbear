"""This module holds the present value of an annuity, a series of equal payments at the end of each period."""

import math

import numba


@numba.njit
def annuity_value(rate: float, n: float) -> float:
    """Return ``(1 - (1 + rate)^(-n))/rate``, the present value of `n` payments of 1.

    The value is `n` at a rate of 0. At a rate of at least 0, the result is within 3 ulps of the exact value.

    Next to a rate of 0, ``(1 + rate)^(-n)`` is close to 1, so ``1 - (1 + rate)^(-n)`` would cancel. The function
    computes it with ``expm1`` and ``log1p`` instead, which keep full precision there.

    Args:
        rate: The interest rate per period, above -1.
        n: The number of payments, above 0; it need not be a whole number.
    """
    if rate == 0.0:
        return n
    else:
        return -math.expm1(-n * math.log1p(rate)) / rate
