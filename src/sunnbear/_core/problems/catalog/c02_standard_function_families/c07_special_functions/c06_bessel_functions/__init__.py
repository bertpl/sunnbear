"""This category holds the Bessel functions and the modified Bessel functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_bessel_function_of_the_1st_kind,
    f02_bessel_function_of_the_2nd_kind,
    f03_modified_bessel_function_of_the_1st_kind,
    f04_modified_bessel_function_of_the_2nd_kind,
)


class BesselFunctions(FormulaCategory):
    """`BesselFunctions` is the category of the Bessel functions and the modified Bessel functions."""

    number = (2, 7, 6)
    name = "Bessel functions"
    description = (
        r"The Bessel function of the 1st kind $J_\nu$ of a real order $\nu$, which starts as $\x^\nu$ at $\x = 0$, "
        r"stays close to 0 over a wide range for a large order, and oscillates with zeros about $\pi$ apart and an "
        r"amplitude that shrinks as $\frac{1}{\sqrt{\x}}$ for a large $\x$; the Bessel function of the 2nd kind "
        r"$Y_\nu$, which oscillates in the same way, but has a pole at $\x = 0$; and the modified Bessel functions, "
        r"which don't oscillate: that of the 1st kind $I_\nu$, which also starts as $\x^\nu$, but then grows like an "
        r"exponential, and that of the 2nd kind $K_\nu$, which falls from a pole at $\x = 0$ and then goes to 0 like "
        "an exponential."
    )
