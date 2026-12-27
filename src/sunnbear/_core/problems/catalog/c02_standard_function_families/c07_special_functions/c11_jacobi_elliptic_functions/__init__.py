"""This category holds the Jacobi elliptic functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_jacobi_elliptic_function_sn


class JacobiEllipticFunctions(FormulaCategory):
    """`JacobiEllipticFunctions` is the category of the Jacobi elliptic functions."""

    number = (2, 7, 11)
    name = "Jacobi elliptic functions"
    description = (
        r"The Jacobi elliptic function $\operatorname{sn}$, a periodic function with a parameter $m$ from 0 to 1 that "
        r"sets its form: a sine at $m = 0$, and a wave with ever longer and flatter crests, close to a square wave, as "
        r"$m$ approaches 1."
    )
