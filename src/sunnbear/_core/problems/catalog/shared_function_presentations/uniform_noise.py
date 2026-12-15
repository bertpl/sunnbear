"""This module declares what a reader sees of `uniform_noise`."""

from sunnbear._core.problems.presentation import SharedFunctionPresentation
from sunnbear._core.utils.math_functions import uniform_noise

from .helpers import symbol_with_argument_latex

UNIFORM_NOISE_PRESENTATION = SharedFunctionPresentation(
    name="Uniform noise",
    function=uniform_noise,
    command=r"\uniformnoise",
    argument_symbols=(r"\x",),
    katex_macro=symbol_with_argument_latex("U"),
    definition=r"\text{a pseudo-random value in } [0, 1) \text{, fixed for each } #1",
    summary=(
        r"Noise that depends only on $\x$: the same $\x$ always gives the same value. Over different values of $\x$, "
        "the noise is distributed like independent uniform random draws."
    ),
    note=r"$\uniformnoise{\x}$ is a pseudo-random value in $[0, 1)$ that is fixed for each $\x$, not a random draw.",
)
