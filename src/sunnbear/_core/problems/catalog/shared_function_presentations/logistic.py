"""This module declares what a reader sees of `logistic`."""

from sunnbear._core.problems.presentation import SharedFunctionPresentation
from sunnbear._core.utils.math_functions import logistic

LOGISTIC_PRESENTATION = SharedFunctionPresentation(
    name="Logistic function",
    function=logistic,
    command=r"\logistic",
    argument_symbols=(r"\x",),
    # \mathopen{} and \mathclose{} remove the space that \left and \right would add outside the parentheses
    katex_macro=r"\sigma\mathopen{}\left(#1\right)\mathclose{}",
    definition=r"\frac{1}{1 + e^{-#1}}",
    summary="The logistic function, an S-shaped rise from 0 to 1.",
    note=r"$\logistic{\x}$ is the logistic function.",
)
