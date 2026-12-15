"""This module declares what a reader sees of `uniform_noise`."""

from sunnbear._core.problems.presentation import SharedFunctionPresentation
from sunnbear._core.utils.math_functions import uniform_noise

UNIFORM_NOISE_PRESENTATION = SharedFunctionPresentation(
    name="Uniform noise",
    function=uniform_noise,
    command=r"\uniformnoise",
    argument_symbols=(r"\x",),
    # \mathopen{} and \mathclose{} remove the space that \left and \right would add outside the parentheses
    katex_macro=r"U\mathopen{}\left(#1\right)\mathclose{}",
    definition=r"\text{a pseudo-random value in } [0, 1) \text{, fixed for each } #1",
    summary=(
        r"Noise that depends only on $\x$: the same $\x$ always gives the same value. Over different values of $\x$, "
        "the noise is distributed like independent uniform random draws."
    ),
    note=(
        r"$\uniformnoise{\x}$ is a pseudo-random value in $[0, 1)$ that is fixed for each $\x$, not a random draw, so "
        "every evaluation of a test problem at the same x-value gives the same value."
    ),
)
