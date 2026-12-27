"""This category holds the Airy functions, their derivatives and the Scorer functions."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_airy_function_ai,
    f02_airy_function_bi,
    f03_derivative_of_the_airy_function_ai,
    f04_derivative_of_the_airy_function_bi,
    f05_scorer_function_gi,
    f06_scorer_function_hi,
)


class AiryFunctions(FormulaCategory):
    """`AiryFunctions` is the category of the Airy functions, their derivatives and the Scorer functions."""

    number = (2, 7, 5)
    name = "Airy functions"
    description = (
        r"The Airy functions $\operatorname{Ai}$ and $\operatorname{Bi}$, the 2 standard solutions of $y'' = \x y$, "
        r"their derivatives, and the Scorer functions $\operatorname{Gi}$ and $\operatorname{Hi}$, which solve the "
        r"same equation with a constant added. All except $\operatorname{Hi}$ oscillate for $\x < 0$, in waves that "
        r"get closer together toward $-\infty$. For $\x > 0$, $\operatorname{Ai}$ decays and $\operatorname{Bi}$ and "
        r"$\operatorname{Hi}$ grow, all 3 faster than an exponential, while $\operatorname{Gi}$ falls slowly, as "
        r"$\frac{1}{\x}$ does."
    )
