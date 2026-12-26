"""This category holds the exponential integrals, the logarithmic integral, and the sine and cosine integrals."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_exponential_integral_ei, f02_logarithmic_integral_li, f03_sine_integral_si, f04_cosine_integral_ci


class ExponentialLogarithmicSineAndCosineIntegrals(FormulaCategory):
    """`ExponentialLogarithmicSineAndCosineIntegrals` is the category of the exponential and related integrals."""

    number = (2, 7, 3)
    name = "Exponential, logarithmic, sine and cosine integrals"
    description = (
        r"The exponential integral $\operatorname{Ei}$, which has a logarithmic singularity at $\x = 0$ and its only "
        r"zero at $\x = 0.3725$, grows as $\frac{e^{\x}}{\x}$ for a large $\x$, and approaches 0 from below toward "
        r"$-\infty$; the logarithmic integral $\operatorname{li}$, which has a logarithmic singularity at $\x = 1$ and "
        r"grows as $\frac{\x}{\ln(\x)}$; the sine integral $\operatorname{Si}$, which rises from 0 and then "
        r"oscillates about its limit $\frac{\pi}{2}$; and the cosine integral $\operatorname{Ci}$, which has a "
        r"logarithmic singularity at $\x = 0$ and then oscillates about 0. The height of the waves of "
        r"$\operatorname{Si}$ and $\operatorname{Ci}$ shrinks as $\frac{1}{\x}$."
    )
