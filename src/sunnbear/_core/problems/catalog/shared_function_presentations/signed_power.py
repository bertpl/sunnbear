"""This module declares what a reader sees of `signed_power`."""

from sunnbear._core.problems.presentation import SharedFunctionPresentation
from sunnbear._core.utils.math_functions import signed_power

SIGNED_POWER_PRESENTATION = SharedFunctionPresentation(
    name="Signed power",
    function=signed_power,
    command=r"\signedpower",
    argument_symbols=(r"\x", "p"),
    katex_macro=r"{#1}^{\langle \pm\:\to\, #2 \rangle}",
    definition=r"\operatorname{sgn}(#1) \, |#1|^{#2}",
    summary=r"A function that raises $\x$ to the power $p$ in a sign-preserving way.",
    note=r"$\signedpower{\x}{p}$ raises $\x$ to the power $p$ in a sign-preserving way.",
)
