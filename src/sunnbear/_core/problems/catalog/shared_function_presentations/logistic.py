"""This module declares what a reader sees of `logistic`."""

from sunnbear._core.problems.presentation import SharedFunctionPresentation
from sunnbear._core.utils.math_functions import logistic

from .helpers import symbol_with_argument_latex

LOGISTIC_PRESENTATION = SharedFunctionPresentation(
    name="Logistic function",
    function=logistic,
    command=r"\logistic",
    argument_symbols=(r"\x",),
    katex_macro=symbol_with_argument_latex(r"\sigma"),
    definition=r"\frac{1}{1 + e^{-#1}}",
    summary="The logistic function, an S-shaped rise from 0 to 1.",
    note=r"$\logistic{\x}$ is the logistic function.",
)
