"""This category holds the exponential integrals, the logarithmic integral, and the sine and cosine integrals."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_exponential_integral_ei,
    f02_logarithmic_integral_li,
    f03_sine_integral_si,
    f04_cosine_integral_ci,
    f05_exponential_integral_e_n,
)


class ExponentialLogarithmicSineAndCosineIntegrals(FormulaCategory):
    """`ExponentialLogarithmicSineAndCosineIntegrals` is the category of the exponential and related integrals."""

    number = (2, 7, 3)
    name = "Exponential, logarithmic, sine and cosine integrals"
    description = (
        r"The exponential integral $\operatorname{Ei}$, which has a logarithmic singularity at $\x = 0$ and its only "
        r"zero at $\x = 0.3725$, grows as $\frac{e^{\x}}{\x}$ for a large $\x$, and approaches 0 from below toward "
        r"$-\infty$. The logarithmic integral $\operatorname{li}$, which has a logarithmic singularity at $\x = 1$ and "
        r"grows as $\frac{\x}{\ln(\x)}$ for a large $\x$. The sine integral $\operatorname{Si}$ and the cosine "
        r"integral $\operatorname{Ci}$, which oscillate about their limits $\frac{\pi}{2}$ and 0 in waves whose height "
        r"shrinks as $\frac{1}{\x}$. The exponential integral $E_n$ of an integer order, which falls to an extremely "
        r"flat tail, from infinity at $\x = 0$ for order 1, and from a finite value there for every higher order."
    )
