"""This module declares what a reader sees of `topologists_sine`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import topologists_sine

TOPOLOGISTS_SINE_PRESENTATION = SharedFunctionPresentation(
    name="Topologist's sine",
    group=SharedFunctionGroup.OSCILLATION,
    function=topologists_sine,
    command=r"\topologistssine",
    argument_symbols=(r"\x", r"\varphi"),
    # \mathopen{} and \mathclose{} remove the space that \left and \right would add outside the parentheses
    katex_macro=r"\operatorname{tsin}\mathopen{}\left(#1, #2\right)\mathclose{}",
    definition=(
        r"\begin{cases} \sin\left(\frac{1}{#1} - #2\right) & \text{if } #1 \ge 10^{-300} \\ -1 & \text{otherwise} "
        r"\end{cases}"
    ),
    summary=(
        r"The topologist's sine $\sin(1/\x - \varphi)$, with the phase $\varphi$: it oscillates ever faster toward "
        r"$\x = 0$, where its roots accumulate. It is $-1$ at every $\x < 10^{-300}$, which includes every $\x \le 0$; "
        r"$10^{-300}$ is close to where $1/\x$ overflows in float64."
    ),
    note=r"$\topologistssine{\x}{\varphi}$ oscillates ever faster toward $\x = 0$, where its roots accumulate.",
)
