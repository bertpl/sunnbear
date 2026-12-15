"""This category holds the exponential integrals, the logarithmic integral, and the sine and cosine integrals."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_exponential_integral_ei, f02_exponential_integral_ei_minus_a_level


class ExponentialLogarithmicSineAndCosineIntegrals(FormulaCategory):
    """`ExponentialLogarithmicSineAndCosineIntegrals` is the category of the exponential and related integrals."""

    number = (2, 12, 4)
    name = "Exponential, logarithmic, sine and cosine integrals"
    description = (
        r"The exponential integral $\operatorname{Ei}$, which has a logarithmic singularity at $\x = 0$ and its only "
        r"zero at $\x = 0.3725$, grows as $\frac{e^{\x}}{\x}$ for a large $\x$, and approaches 0 from below toward "
        r"$-\infty$."
    )
