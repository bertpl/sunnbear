"""This category holds the error function and the functions related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_fresnel_integral_c, f02_fresnel_integral_s, f03_imaginary_error_function, f04_dawson_function


class ErrorFunctionAndRelatedFunctions(FormulaCategory):
    """`ErrorFunctionAndRelatedFunctions` is the category of the error function and the functions related to it."""

    number = (2, 12, 6)
    name = "Error function and related functions"
    description = (
        r"The Fresnel integrals, the imaginary error function and the Dawson function, which all follow from the error "
        r"function at a complex argument. The Fresnel integrals $C$ and $S$ are the integrals of "
        r"$\cos\left(\frac{\pi t^2}{2}\right)$ and $\sin\left(\frac{\pi t^2}{2}\right)$ from $t = 0$ to $\x$; they "
        r"rise from 0 and then oscillate about their limit $\frac{1}{2}$, with ripples that get lower and narrower as "
        r"$\x$ grows. The imaginary error function $\operatorname{erfi}$ grows about as $\frac{e^{\x^2}}{\x}$. The "
        r"Dawson function is the product of $\operatorname{erfi}$ and $\frac{\sqrt{\pi}}{2} e^{-\x^2}$; it rises to a "
        r"maximum and then slowly decays about as $\frac{1}{2 \x}$."
    )
