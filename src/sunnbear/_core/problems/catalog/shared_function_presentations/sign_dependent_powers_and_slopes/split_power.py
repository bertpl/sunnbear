"""This module declares what a reader sees of `split_power`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import split_power

from .helpers import value_per_sign_latex

SPLIT_POWER_PRESENTATION = SharedFunctionPresentation(
    name="Split power",
    group=SharedFunctionGroup.SIGN_DEPENDENT_POWERS_AND_SLOPES,
    function=split_power,
    command=r"\splitpower",
    argument_symbols=(r"\x", "p_{-}", "p_{+}"),
    katex_macro=rf"{{#1}}^{{{value_per_sign_latex(negative='#2', positive='#3')}}}",
    definition=(
        r"\begin{cases} "
        r"{#1}^{#3} & \text{if } #1 > 0 \\ "
        r"0 & \text{if } #1 = 0 \\ "
        r"-|#1|^{#2} & \text{if } #1 < 0 "
        r"\end{cases}"
    ),
    summary=(
        r"A function that raises a positive $\x$ to the power $p_{+}$ and a negative $\x$ to the power $p_{-}$, in a "
        "sign-preserving way."
    ),
    note=(
        r"$\splitpower{\x}{p_{-}}{p_{+}}$ raises a positive $\x$ to the power $p_{+}$ and a negative $\x$ to the power "
        "$p_{-}$, in a sign-preserving way."
    ),
)
