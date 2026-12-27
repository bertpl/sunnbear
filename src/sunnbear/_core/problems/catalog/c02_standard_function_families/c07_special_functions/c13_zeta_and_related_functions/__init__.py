"""This category holds the Riemann zeta function and functions related to it.

The polylogarithm ``Li_s`` is related to the zeta function through its value at 1, which is ``zeta(s)`` for ``s > 1``.
The Clausen function is the imaginary part of the polylogarithm on the unit circle.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_riemann_zeta_function, f02_polylogarithm, f03_clausen_function


class ZetaAndRelatedFunctions(FormulaCategory):
    """`ZetaAndRelatedFunctions` is the category of the Riemann zeta function and functions related to it."""

    number = (2, 7, 13)
    name = "Zeta and related functions"
    description = (
        r"On the real line, the Riemann zeta function $\zeta$ falls from infinity at its pole $\x = 1$ toward its "
        r"limit 1 for a large $\x$. Between $\x = -2$ and the pole, $\zeta$ falls from 0 toward minus infinity. The "
        r"trivial zeros of $\zeta$ lie at the negative even integers, and the humps between them grow faster than any "
        r"exponential as $\x$ goes to $-\infty$. The polylogarithm, a family of functions that contains the logarithm, "
        r"has its root at 0, and depending on its order it goes to infinity at $\x = 1$ or stays finite there. The "
        r"Clausen function, the imaginary part of the polylogarithm on the unit circle, is a wave whose shape lies "
        r"between a sawtooth and a sine, with roots that are alternately steep and gentle."
    )
