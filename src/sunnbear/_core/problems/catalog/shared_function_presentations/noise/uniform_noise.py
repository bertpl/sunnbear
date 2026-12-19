"""This module declares what a reader sees of `uniform_noise`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import uniform_noise

UNIFORM_NOISE_PRESENTATION = SharedFunctionPresentation(
    name="Uniform noise",
    group=SharedFunctionGroup.NOISE,
    function=uniform_noise,
    command=r"\uniformnoise",
    argument_symbols=(r"\x",),
    katex_macro=SharedFunctionPresentation.symbol_with_argument_latex("U"),
    definition=r"\text{a pseudo-random value in } [0, 1) \text{, fixed for each } #1",
    summary=(
        r"Noise that depends only on $\x$: the same $\x$ always gives the same value. The 64 bits of $\x$ are "
        "scrambled by the mixing step of the random number generator splitmix64, and the first 53 bits of the "
        "result are read as a fraction in $[0, 1)$. Even 2 neighboring floats get unrelated values: over different "
        r"values of $\x$, the noise is distributed like independent uniform random draws."
    ),
    note=(
        r"$\uniformnoise{\x}$ is not a random draw: every evaluation at the same $\x$ gives the same value, so $f$ "
        r"is a deterministic function of $\x$."
    ),
)
