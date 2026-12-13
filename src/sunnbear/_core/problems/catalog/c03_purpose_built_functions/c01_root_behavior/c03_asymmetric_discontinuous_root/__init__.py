"""This category holds functions that change sign at a jump, with a limit of 0 on 1 side of the jump only.

Its formula is a line that jumps up where it crosses 0: the line continues on 1 side of the jump, and lies higher on
the other. Unlike `HeavisideStep`, which is constant on both sides of its jump, the formula keeps the line's slope
on both sides.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_one_sided_discontinuity


class AsymmetricDiscontinuousRoot(FormulaCategory):
    """`AsymmetricDiscontinuousRoot` is the category of functions that change sign at a jump with 0 as 1 side's limit."""

    number = (3, 1, 3)
    name = "Asymmetric discontinuous root"
    description = (
        "A line that jumps up where it crosses 0, so that it changes sign at the jump without a root. The jump ranges "
        "from nearly 0, where the line is nearly continuous, to far larger than the line's rise over the interval."
    )
