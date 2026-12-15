"""This module declares what a reader sees of `tiny_linear_term`."""

from sunnbear._core.problems.presentation import SharedFunctionPresentation
from sunnbear._core.utils.math_functions import tiny_linear_term

TINY_LINEAR_TERM_PRESENTATION = SharedFunctionPresentation(
    name="Tiny linear term",
    function=tiny_linear_term,
    command=r"\tinylinearterm",
    argument_symbols=(r"\x",),
    # \mathopen{} and \mathclose{} remove the space that \left and \right would add outside the parentheses
    katex_macro=r"\tau\mathopen{}\left(#1\right)\mathclose{}",
    definition=r"2^{-918} \, #1",
    summary=(
        r"A line through 0 with a slope of about $4.5 \cdot 10^{-277}$. The slope is the smallest normal float64 "
        "value, $2^{-1022}$, divided twice by the machine epsilon, $2^{-52}$. That margin keeps "
        r"$\tinylinearterm{\x}$ from underflowing for $|\x|$ down to $2^{-104}$, about $5 \cdot 10^{-32}$."
    ),
    note=(
        r"$\tinylinearterm{\x}$ keeps a function from being exactly 0 next to a root, where float64 makes the "
        "function's other terms 0. Elsewhere, the term is too small to matter."
    ),
)
