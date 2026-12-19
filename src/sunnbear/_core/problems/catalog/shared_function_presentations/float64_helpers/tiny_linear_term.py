"""This module declares what a reader sees of `tiny_linear_term`."""

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentation
from sunnbear._core.utils.math_functions import tiny_linear_term

TINY_LINEAR_TERM_PRESENTATION = SharedFunctionPresentation(
    name="Tiny linear term",
    group=SharedFunctionGroup.FLOAT64_HELPERS,
    function=tiny_linear_term,
    command=r"\tinylinearterm",
    argument_symbols=(r"\x",),
    katex_macro=SharedFunctionPresentation.symbol_with_argument_latex(r"\tau"),
    definition=r"2^{-918} \, #1",
    summary=(
        "A linear term that removes the interval of exact zeros that float64 can create around a root. Its slope is "
        r"so small that the term only matters there, yet large enough that $\tinylinearterm{\x}$ keeps full "
        r"precision down to $|\x| \approx 5 \cdot 10^{-32}$."
    ),
    note=(
        r"$\tinylinearterm{\x}$ keeps $f$ from being exactly 0 on a whole interval around a root, where the rest of "
        "$f$ evaluates to 0 in float64, e.g. due to underflow or numerical cancellation. Where the rest of $f$ "
        r"exceeds about $10^{-260} \, |\x|$, $\tinylinearterm{\x}$ is lost in rounding, and keeps $f$ unchanged."
    ),
)
