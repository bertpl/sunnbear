"""This module holds the shared code of the formulas that stretch x about the upper bound of the interval.

The function of such a formula overflows not far right of the interval. ``c`` shifts x for ``c >= 0``. For ``c < 0``, a
shift could evaluate the function so far right of the upper bound that it overflows, so ``c`` stretches x about that
bound instead.
"""

import numba

from sunnbear._core.problems.presentation import OtherEffectOfC
from sunnbear._core.utils.math_functions import offset_from_root


# The formulas' `parametrized_fun` calls this function, so numba compiles it, and it stays a module-level function.
@numba.njit
def position_and_offset_stretched_about_upper_bound(x: float, c: float, r: float, b: float) -> tuple[float, float]:
    """Return the position ``u`` of ``x`` on the function's own axis, and its offset ``u - r`` from the root.

    Args:
        x: The x-value.
        c: The value of ``c``.
        r: The root at ``c = 0``.
        b: The upper bound of the interval, above ``r`` and above ``r + c``.
    """
    offset = offset_from_root(x, c, r)
    if c >= 0.0:
        return x - c, offset
    else:
        # stretching x about b multiplies its distance from b, and its offset from the moved root r + c, by the same
        # factor
        stretch_factor = (b - r) / (b - r - c)
        return b - (b - x) * stretch_factor, offset * stretch_factor


# ==================================================================================================
#  Presentation
# ==================================================================================================
# This is the LaTeX of the position ``u`` that `position_and_offset_stretched_about_upper_bound` returns.
POSITION_STRETCHED_ABOUT_UPPER_BOUND_LATEX = (
    r"\begin{cases} \x - \c & \text{for}\: \c \ge 0 \\ \param{b} - \frac{\param{b} - \param{r}}{\param{b} - "
    r"\param{r} - \c} (\param{b} - \x) & \text{for}\: \c < 0 \end{cases}"
)

STRETCH_ABOUT_UPPER_BOUND_EFFECT_OF_C = OtherEffectOfC(
    sentence=(
        "Shifts the function along the x-axis, or stretches it about the upper bound of the interval when the shift "
        "would move the function left."
    )
)


def stretch_about_upper_bound_note(function_latex: str) -> str:
    """Return the note on why a negative ``c`` stretches x.

    Args:
        function_latex: The symbol of the function that overflows, as LaTeX without dollar signs.
    """
    return (
        r"For a negative $\c$, $\x$ is stretched about the upper bound, because a shift could evaluate "
        rf"${function_latex}$ so far right of that bound that ${function_latex}$ overflows."
    )
