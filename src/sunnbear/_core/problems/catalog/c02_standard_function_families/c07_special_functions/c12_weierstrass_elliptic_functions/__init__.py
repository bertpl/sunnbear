"""This category holds the Weierstrass elliptic functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_weierstrass_elliptic_function, f02_weierstrass_zeta_function, f03_weierstrass_sigma_function


class WeierstrassEllipticFunctions(FormulaCategory):
    """`WeierstrassEllipticFunctions` is the category of the Weierstrass elliptic functions."""

    number = (2, 7, 12)
    name = "Weierstrass elliptic functions"
    description = (
        r"The Weierstrass elliptic function $\wp$, a periodic function with a double pole in every period, and the "
        r"Weierstrass zeta and sigma functions, which follow from it by integration. A parameter from 0 to 1, the "
        r"nome, sets the lattice of the poles and with it the form of all 3 functions."
    )
