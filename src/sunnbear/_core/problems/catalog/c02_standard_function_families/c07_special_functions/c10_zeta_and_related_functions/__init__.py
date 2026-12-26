"""This category holds the Riemann zeta function and functions related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_riemann_zeta_function, f03_clausen_function


class ZetaAndRelatedFunctions(FormulaCategory):
    """`ZetaAndRelatedFunctions` is the category of the Riemann zeta function and functions related to it."""

    number = (2, 7, 10)
    name = "Zeta and related functions"
    description = (
        r"On the real line, the Riemann zeta function $\zeta$ falls from infinity at its pole $\x = 1$ toward its "
        r"limit 1 for a large $\x$. Between $\x = -2$ and the pole, it falls from 0 toward minus infinity. Its trivial "
        r"zeros lie at the negative even integers, and the humps between them grow faster than any exponential as $\x$ "
        r"goes to $-\infty$. The Clausen function, the imaginary part of the polylogarithm on the unit circle, is a "
        r"wave whose shape lies between a sawtooth and a sine, with roots that are alternately steep and gentle."
    )
