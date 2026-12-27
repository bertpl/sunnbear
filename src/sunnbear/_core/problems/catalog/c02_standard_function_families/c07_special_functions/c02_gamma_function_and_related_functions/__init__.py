"""This category holds the gamma function and functions related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_gamma_function,
    f02_stirlings_approximation,
    f03_digamma_function,
    f04_log_gamma_function,
    f05_barnes_g_function,
    f06_reciprocal_gamma_function,
    f07_hadamards_gamma_function,
    f08_polygamma_function,
)


class GammaFunctionAndRelatedFunctions(FormulaCategory):
    """`GammaFunctionAndRelatedFunctions` is the category of the gamma function and functions related to it."""

    number = (2, 7, 2)
    name = "Gamma function and related functions"
    description = (
        r"The gamma function $\Gamma$, which grows faster than any exponential for a large $\x$, and has a pole at "
        r"each integer $\x \le 0$ and 1 extremum between each 2 adjacent poles; the magnitude of those extrema "
        r"shrinks toward $-\infty$ about as fast as $\Gamma$ grows toward $+\infty$. Stirling's approximation of the "
        r"factorial grows as fast as $\Gamma$, and has neither poles nor extrema. The digamma function "
        r"$\frac{\Gamma'}{\Gamma}$ and the logarithm of $|\Gamma|$ have the poles of $\Gamma$; for a large $\x$, the "
        "first grows as slowly as a logarithm, and the second a little faster than a line. The polygamma functions are "
        r"the derivatives of the digamma function; they have the same poles, and go to 0 for a large $\x$. The Barnes "
        r"G function, the reciprocal $\frac{1}{\Gamma}$ and Hadamard's gamma function have no poles: the Barnes G "
        r"function and the reciprocal have a zero at each integer $\x \le 0$, and Hadamard's gamma function is "
        "positive everywhere."
    )
