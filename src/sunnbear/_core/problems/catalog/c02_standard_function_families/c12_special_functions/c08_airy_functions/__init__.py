"""This category holds the Airy functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_airy_function_ai, f02_airy_function_bi


class AiryFunctions(FormulaCategory):
    """`AiryFunctions` is the category of the Airy functions."""

    number = (2, 12, 8)
    name = "Airy functions"
    description = (
        r"The Airy functions $\operatorname{Ai}$ and $\operatorname{Bi}$, the 2 standard solutions of $y'' = \x y$. "
        r"Both oscillate for $\x < 0$, with zeros that get closer together toward $-\infty$. For $\x > 0$, "
        r"$\operatorname{Ai}$ decays and $\operatorname{Bi}$ grows, both faster than an exponential."
    )
