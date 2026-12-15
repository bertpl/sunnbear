"""This module holds the evaluation of a polynomial by Horner's rule, for the rational approximations of the package.

Both functions take the coefficients from the highest power down, as the Cephes Math Library stores them.
"""

import numba


@numba.njit
def evaluate_polynomial(x: float, coefficients: tuple) -> float:
    """Return the polynomial with `coefficients`, from the highest power down, at `x`, by Horner's rule."""
    result = coefficients[0]
    for coefficient in coefficients[1:]:
        result = result * x + coefficient
    return result


@numba.njit
def evaluate_monic_polynomial(x: float, coefficients: tuple) -> float:
    """Return the polynomial with leading coefficient 1 and the other `coefficients`, from the highest power down."""
    result = x + coefficients[0]
    for coefficient in coefficients[1:]:
        result = result * x + coefficient
    return result
