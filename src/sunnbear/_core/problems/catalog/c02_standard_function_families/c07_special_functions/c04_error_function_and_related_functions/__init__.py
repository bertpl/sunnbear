"""This category holds the error function and the functions related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_fresnel_integral_c,
    f02_fresnel_integral_s,
    f03_imaginary_error_function,
    f04_dawson_function,
    f05_error_function,
)


class ErrorFunctionAndRelatedFunctions(FormulaCategory):
    """`ErrorFunctionAndRelatedFunctions` is the category of the error function and the functions related to it."""

    number = (2, 7, 4)
    name = "Error function and related functions"
    description = (
        r"The Fresnel integrals $C$ and $S$, which oscillate about their limit $\frac{1}{2}$ with ripples that get "
        r"lower and narrower as $\x$ grows, the imaginary error function $\operatorname{erfi}$, which grows about as "
        r"$\frac{e^{\x^2}}{\x}$, and the Dawson function, which rises to a maximum and then decays about as "
        r"$\frac{1}{2 \x}$. All of them follow from the error function at a complex argument. The error function "
        r"$\operatorname{erf}$ itself rises from $-1$ to 1 in 1 smooth step, and is extremely flat on both sides of "
        "that step."
    )
