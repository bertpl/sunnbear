"""This category holds the Fresnel integrals, relatives of the error function."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_fresnel_integral_c, f02_fresnel_integral_s


class ErrorFunctionAndRelatedFunctions(FormulaCategory):
    """`ErrorFunctionAndRelatedFunctions` is the category of the error function and the functions related to it."""

    number = (2, 12, 6)
    name = "Error function and related functions"
    description = (
        r"The Fresnel integrals $C$ and $S$, the integrals of $\cos\left(\frac{\pi t^2}{2}\right)$ and "
        r"$\sin\left(\frac{\pi t^2}{2}\right)$ from $t = 0$ to $\x$, which follow from the error function at a complex "
        r"argument. They rise from 0 and then oscillate about their limit $\frac{1}{2}$, with ripples that get lower "
        r"and narrower as $\x$ grows."
    )
