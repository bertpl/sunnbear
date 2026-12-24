"""This category holds the error function and the functions related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_fresnel_integral_c, f02_fresnel_integral_s, f03_imaginary_error_function, f04_dawson_function


class ErrorFunctionAndRelatedFunctions(FormulaCategory):
    """`ErrorFunctionAndRelatedFunctions` is the category of the error function and the functions related to it."""

    number = (2, 12, 6)
    name = "Error function and related functions"
    description = (
        r"The Fresnel integrals $C$ and $S$, the integrals of $\cos\left(\frac{\pi t^2}{2}\right)$ and "
        r"$\sin\left(\frac{\pi t^2}{2}\right)$ from $t = 0$ to $\x$, which rise from 0 and then oscillate about their "
        r"limit $\frac{1}{2}$, with ripples that get lower and narrower as $\x$ grows; the imaginary error function "
        r"$\operatorname{erfi}$, which grows about as $\frac{e^{\x^2}}{\x}$; and the Dawson function, the product of "
        r"$\operatorname{erfi}$ and $\frac{\sqrt{\pi}}{2} e^{-\x^2}$, which rises to a maximum and then slowly decays "
        r"about as $\frac{1}{2 \x}$. All of them follow from the error function at a complex argument."
    )
