"""This module holds what the formulas of the complete elliptic integrals share: how ``c`` moves their root.

The functions depend on the parameter ``m``, whose domain ends at 1. ``y`` is the value of ``m`` at which the formula
evaluates the function for a given ``x`` and ``c``, and the root at ``c = 0`` is ``1 - d``.
"""

import numba

from sunnbear._core.utils.double_double import two_sum
from sunnbear._core.utils.math_functions import offset_from_root

# This is the LaTeX of y. The function `complementary_parameter_and_offset` computes its complement, 1 - y.
POSITION_IN_DOMAIN_UP_TO_1_LATEX = (
    r"\begin{cases} 1 - \frac{\param{d}}{\param{d} - \c} (1 - \x) & \text{for}\: \c < 0 \\ \x - \c & "
    r"\text{for}\: \c \ge 0 \end{cases}"
)

COMPLEMENTARY_PARAMETER_AND_OFFSET_NOTE = (
    r"The formula computes $1 - \tmp{y}$, not $\tmp{y}$, so that it keeps full precision next to $\tmp{y} = 1$. It "
    r"uses the exact values of $1 - \x$ and $\param{d} - \c$ to compute the offset of $\x$ from the root, so that at "
    r"most 1 float of $\x$ around the root gives an offset of 0."
)


@numba.njit
def complementary_parameter_and_offset(x: float, c: float, d: float) -> tuple[float, float]:
    """Return ``m1 = 1 - y`` and its offset ``m1 - d`` from its value at the root.

    ``c`` moves the root from ``x = 1 - d`` to ``x = 1 - d + c``:

    - for ``c >= 0``, x is shifted;
    - for ``c < 0``, a shift would move the end of the domain toward the upper bound, so x is stretched about that end.

    The offset is computed from the exact values of ``1 - x`` and ``d - c``, so that it keeps full precision next to the
    root, where ``m1`` itself is rounded.
    """
    one_minus_x = two_sum(1.0, -x)
    offset = offset_from_root(one_minus_x.hi, -c, d) + one_minus_x.lo
    if c < 0.0:
        stretch_factor = d / (d - c)
        return one_minus_x.hi * stretch_factor, offset * stretch_factor
    else:
        return one_minus_x.hi + c, offset
