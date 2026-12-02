"""This module holds the logistic function, softplus, and the difference of 2 values of softplus.

Softplus, ``log(1 + e^y)``, is the integral of the logistic function. Each function here is computed from ``exp`` of
an argument of at most 0, so it does not overflow for any finite argument.
"""

import math

import numba


@numba.njit
def logistic(y: float) -> float:
    """Return the logistic function ``1/(1 + e^-y)``, between 0 and 1."""
    if y >= 0.0:
        return 1.0 / (1.0 + math.exp(-y))
    else:
        exp_y = math.exp(y)
        return exp_y / (1.0 + exp_y)


@numba.njit
def softplus(y: float) -> float:
    """Return softplus, ``log(1 + e^y)``, computed as ``max(y, 0) + log1p(e^-|y|)``."""
    return max(y, 0.0) + math.log1p(math.exp(-abs(y)))


@numba.njit
def softplus_difference(y: float, dy: float) -> float:
    """Return ``softplus(y + dy) - softplus(y)``, with full precision next to ``dy = 0``.

    The difference equals ``log1p(logistic(y)*expm1(dy))``, which keeps full precision next to ``dy = 0``;
    subtracting the 2 values of softplus would cancel their leading digits there. Where the argument of ``log1p`` lies
    below -1/2, it nears -1 and ``log1p`` would lose precision; there the 2 values differ by more than ``log(2)``, and
    the function subtracts them directly.
    """
    argument = logistic(y) * math.expm1(dy)
    if argument > -0.5:
        return math.log1p(argument)
    else:
        return softplus(y + dy) - softplus(y)
