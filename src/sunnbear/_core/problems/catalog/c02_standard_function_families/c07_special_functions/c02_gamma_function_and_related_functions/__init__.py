"""This category holds the gamma function and functions related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_gamma_function, f02_stirlings_approximation


class GammaFunctionAndRelatedFunctions(FormulaCategory):
    """`GammaFunctionAndRelatedFunctions` is the category of the gamma function and functions related to it."""

    number = (2, 7, 2)
    name = "Gamma function and related functions"
    description = (
        r"The gamma function $\Gamma$, which grows faster than any exponential for a large $\x$, and has a pole at "
        r"each integer $\x \le 0$ and 1 extremum between each 2 adjacent poles; the magnitude of those extrema "
        r"shrinks toward $-\infty$ about as fast as $\Gamma$ grows toward $+\infty$. Stirling's approximation of the "
        r"factorial grows as fast as $\Gamma$, and has neither poles nor extrema."
    )
