"""This category holds the theta functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_jacobi_theta_function_1, f02_jacobi_theta_function_3


class ThetaFunctions(FormulaCategory):
    """`ThetaFunctions` is the category of the theta functions."""

    number = (2, 7, 10)
    name = "Theta functions"
    description = (
        "Jacobi theta functions, which are periodic, with a parameter from 0 to 1, the nome, that sets their form. "
        "The 1st is close to a sine for a small nome, and a row of narrow peaks, alternately up and down, for a nome "
        "close to 1. The 3rd is always positive: close to a cosine around the value 1 for a small nome, and a row of "
        "narrow peaks that all point up for a nome close to 1."
    )
