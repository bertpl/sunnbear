"""This module declares what a reader sees of `split_slope`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import split_slope

from .helpers import value_per_sign_latex

SPLIT_SLOPE_PRESENTATION = SharedFunctionPresentation(
    name="Split slope",
    group=SharedFunctionGroup.SIGN_DEPENDENT_POWERS_AND_SLOPES,
    function=split_slope,
    command=r"\splitslope",
    argument_symbols=(r"\x", "s_{-}", "s_{+}"),
    katex_macro=rf"{value_per_sign_latex(negative='#2', positive='#3')} \, #1",
    definition=r"\begin{cases} #3 \, #1 & \text{if } #1 \ge 0 \\ #2 \, #1 & \text{otherwise} \end{cases}",
    summary=(
        r"A continuous, piecewise linear function with a kink at 0, where its derivative jumps from $s_{-}$ to $s_{+}$."
    ),
    note=r"$\splitslope{\x}{s_{-}}{s_{+}}$ has the slope $s_{+}$ for a positive $\x$ and $s_{-}$ for a negative $\x$.",
)
