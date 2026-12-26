"""This module holds the evaluation of a polynomial by Horner's rule, for the approximations and series of the package.

`evaluate_polynomial` and `evaluate_monic_polynomial` take the coefficients from the highest power down, as the Cephes
Math Library stores them; `evaluate_polynomial_in_ascending_powers` takes them from the constant term up, as Boost.Math
and a Taylor series list them.
"""

import numba
import numpy as np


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


@numba.njit
def evaluate_polynomial_in_ascending_powers(x: float, coefficients: tuple | np.ndarray) -> float:
    """Return the polynomial with `coefficients`, from the constant term up, at `x`, by Horner's rule."""
    result = coefficients[-1]
    for k in range(len(coefficients) - 2, -1, -1):
        result = result * x + coefficients[k]
    return result
