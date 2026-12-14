"""This module holds `PowerSeries`, a truncated power series with double-double and float64 coefficients.

The low-order terms of a power series need double-double coefficients, but from some order on, a term is so small
against the sum that a float64 coefficient and float64 arithmetic keep its error below 2^-106 of the sum; those terms
are summed in float64, which costs a fraction of the time.
"""

from fractions import Fraction
from typing import NamedTuple

import numba

from .arithmetic import dd_add, dd_mul
from .double_double import DoubleDouble


class PowerSeries(NamedTuple):
    """The coefficients of a polynomial ``c_0 + c_1*w + ... + c_n*w^n``, split into 2 tuples, each highest power first.

    ``double_double_coefficients`` holds ``c_k`` for the lowest powers as double-doubles, and ``float_coefficients``
    holds the higher powers as float64 values. `evaluate_power_series` computes the polynomial.
    """

    double_double_coefficients: tuple[DoubleDouble, ...]
    float_coefficients: tuple[float, ...]

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_fractions(cls, coefficients: list[Fraction], *, n_double_double: int) -> "PowerSeries":
        """Return the series of `coefficients`, lowest power first, with the lowest `n_double_double` as double-doubles.

        This method runs in plain Python only, for the series that a module computes when it is imported.
        """
        return cls(
            tuple(DoubleDouble.from_fraction(c) for c in reversed(coefficients[:n_double_double])),
            tuple(float(c) for c in reversed(coefficients[n_double_double:])),
        )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# numba cannot compile a method of `PowerSeries`, so its evaluation is a module-level function.
@numba.njit
def evaluate_power_series(series: PowerSeries, w: DoubleDouble) -> DoubleDouble:
    """Return the polynomial of `series` at `w`, by Horner's rule: first the float64 part at ``w.hi``, then the rest."""
    tail = 0.0
    for c in series.float_coefficients:
        tail = tail * w.hi + c
    value = DoubleDouble(tail, 0.0)
    for c in series.double_double_coefficients:
        value = dd_add(dd_mul(value, w), c)
    return value
