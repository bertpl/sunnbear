"""This module declares what a reader sees of `topologists_sine`."""

from sunnbear._core.problems.presentation import SharedFunctionPresentation
from sunnbear._core.utils.math_functions import topologists_sine

TOPOLOGISTS_SINE_PRESENTATION = SharedFunctionPresentation(
    name="Topologist's sine",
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
        r"The topologist's sine $\sin(1/\x)$, with the phase $\varphi$: it oscillates ever faster toward $\x = 0$, "
        r"where its roots accumulate. It is $-1$ for $\x \le 0$, and wherever $1/\x$ exceeds $10^{300}$, close to "
        r"where $1/\x$ overflows in float64."
    ),
    note=(
        r"$\topologistssine{\x}{\varphi}$ is the topologist's sine $\sin(1/\x - \varphi)$, whose roots accumulate at "
        r"$\x = 0$."
    ),
)
