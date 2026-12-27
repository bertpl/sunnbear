"""This category holds the theta functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_jacobi_theta_function


class ThetaFunctions(FormulaCategory):
    """`ThetaFunctions` is the category of the theta functions."""

    number = (2, 7, 10)
    name = "Theta functions"
    description = (
        r"The 1st Jacobi theta function, a periodic function with a parameter from 0 to 1, the nome, that sets its "
        r"form: close to a sine for a small nome, and a row of narrow peaks, alternately up and down, for a nome close "
        r"to 1."
    )
