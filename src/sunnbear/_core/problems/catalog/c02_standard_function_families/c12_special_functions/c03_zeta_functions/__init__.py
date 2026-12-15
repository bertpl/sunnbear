"""This category holds the zeta functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_riemann_zeta_function


class ZetaFunctions(FormulaCategory):
    """`ZetaFunctions` is the category of the zeta functions."""

    number = (2, 12, 3)
    name = "Zeta functions"
    description = (
        r"The Riemann zeta function $\zeta$ on the real line, which falls from its pole at $\x = 1$ toward its limit 1 "
        r"for a large $\x$, falls from 0 at $\x = -2$ toward minus infinity on the pole's left, and has its trivial "
        r"zeros at the negative even integers, between humps whose heights grow faster than any exponential toward "
        r"$-\infty$."
    )
