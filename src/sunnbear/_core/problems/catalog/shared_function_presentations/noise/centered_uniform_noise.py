"""This module declares what a reader sees of `centered_uniform_noise`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import centered_uniform_noise

CENTERED_UNIFORM_NOISE_PRESENTATION = SharedFunctionPresentation(
    name="Centered uniform noise",
    group=SharedFunctionGroup.NOISE,
    function=centered_uniform_noise,
    command=r"\centereduniformnoise",
    argument_symbols=(r"\x",),
    katex_macro=SharedFunctionPresentation.symbol_with_argument_latex(r"U_{\pm}"),
    definition=r"2 \uniformnoise{#1} - 1",
    summary=(
        r"The uniform noise $\uniformnoise{\x}$, scaled and shifted so that its values are spread evenly over "
        r"$[-1, 1)$, around 0."
    ),
)
