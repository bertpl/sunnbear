"""This category holds the Bessel functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_bessel_function_of_the_first_kind


class BesselFunctions(FormulaCategory):
    """`BesselFunctions` is the category of the Bessel functions."""

    number = (2, 12, 5)
    name = "Bessel functions"
    description = (
        r"The Bessel function of the first kind $J_\nu$ of a real order $\nu$, which starts as $\x^\nu$ at $\x = 0$, "
        r"stays close to 0 over a wide range for a large order, and oscillates with zeros about $\pi$ apart and an "
        r"amplitude that shrinks as $\frac{1}{\sqrt{\x}}$ for a large $\x$."
    )
