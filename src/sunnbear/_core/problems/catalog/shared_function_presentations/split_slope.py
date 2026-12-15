"""This module declares what a reader sees of `split_slope`."""

from sunnbear._core.problems.presentation import SharedFunctionPresentation
from sunnbear._core.utils.math_functions import split_slope

from .helpers import value_per_sign_latex

SPLIT_SLOPE_PRESENTATION = SharedFunctionPresentation(
    name="Split slope",
    function=split_slope,
    command=r"\splitslope",
    argument_symbols=(r"\x", "s_{-}", "s_{+}"),
    katex_macro=rf"{value_per_sign_latex(negative='#2', positive='#3')} \, #1",
    definition=r"\begin{cases} #2 \, #1 & \text{if } #1 \le 0 \\ #3 \, #1 & \text{otherwise} \end{cases}",
    summary=r"A line that bends at 0: its slope is $s_{-}$ for a negative $\x$ and $s_{+}$ for a positive one.",
)
