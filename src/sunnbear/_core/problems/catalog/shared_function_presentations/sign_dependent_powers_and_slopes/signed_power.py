"""This module declares what a reader sees of `signed_power`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import signed_power

SIGNED_POWER_PRESENTATION = SharedFunctionPresentation(
    name="Signed power",
    group=SharedFunctionGroup.SIGN_DEPENDENT_POWERS_AND_SLOPES,
    function=signed_power,
    command=r"\signedpower",
    argument_symbols=(r"\x", "p"),
    katex_macro=r"{#1}^{\langle \pm\:\to\, #2 \rangle}",
    definition=(
        r"\begin{cases} 0 & \text{if } #1 = 0 \\ \operatorname{sgn}(#1) \, |#1|^{#2} & \text{otherwise} \end{cases}"
    ),
    summary=r"A function that raises $\x$ to the power $p$ in a sign-preserving way.",
    note=r"$\signedpower{\x}{p}$ raises $\x$ to the power $p$ in a sign-preserving way.",
)
