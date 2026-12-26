"""This category holds the Riemann zeta function and functions related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_riemann_zeta_function, f03_clausen_function


class ZetaAndRelatedFunctions(FormulaCategory):
    """`ZetaAndRelatedFunctions` is the category of the Riemann zeta function and functions related to it."""

    number = (2, 7, 10)
    name = "Zeta and related functions"
    description = (
        r"The Riemann zeta function $\zeta$ on the real line, which falls from its pole at $\x = 1$ toward its limit 1 "
        r"for a large $\x$, falls from 0 at $\x = -2$ toward minus infinity on the pole's left, and has its trivial "
        r"zeros at the negative even integers, between humps whose heights grow faster than any exponential toward "
        r"$-\infty$. The Clausen function, the imaginary part of the polylogarithm on the unit circle, is a wave whose "
        r"shape lies between a sawtooth and a sine, with roots that are alternately steep and gentle."
    )
