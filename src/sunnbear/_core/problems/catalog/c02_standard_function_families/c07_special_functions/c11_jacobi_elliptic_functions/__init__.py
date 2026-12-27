"""This category holds the Jacobi elliptic functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_jacobi_elliptic_function_sn, f02_jacobi_elliptic_function_cn, f03_jacobi_elliptic_function_dn


class JacobiEllipticFunctions(FormulaCategory):
    """`JacobiEllipticFunctions` is the category of the Jacobi elliptic functions."""

    number = (2, 7, 11)
    name = "Jacobi elliptic functions"
    description = (
        r"The Jacobi elliptic functions $\operatorname{sn}$, $\operatorname{cn}$ and $\operatorname{dn}$, which are "
        r"periodic, with a parameter $m$ from 0 to 1 that sets their form. At $m = 0$, they are a sine, a cosine and "
        r"the constant 1. As $m$ approaches 1, $\operatorname{sn}$ becomes a wave with ever longer and flatter crests, "
        r"close to a square wave. $\operatorname{cn}$ becomes a row of pulses, alternately up and down, and "
        r"$\operatorname{dn}$ becomes a row of pulses that all point up."
    )
