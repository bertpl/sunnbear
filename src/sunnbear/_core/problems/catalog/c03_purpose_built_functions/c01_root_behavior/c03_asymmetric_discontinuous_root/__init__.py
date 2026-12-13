"""This category holds functions that jump at their sign change on 1 side only.

Its formula is a line that jumps up at its root: the line continues on 1 side of the jump, and lies higher on the
other. Unlike the Heaviside step (2.7.1), which is constant on both sides of its jump, it keeps the line's slope on
both sides.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_one_sided_discontinuity


class AsymmetricDiscontinuousRoot(FormulaCategory):
    """`AsymmetricDiscontinuousRoot` is the category of functions that jump at their sign change on 1 side only."""

    number = (3, 1, 3)
    name = "Asymmetric discontinuous root"
    description = (
        "A line that jumps up where it crosses 0, so that it changes sign at the jump without a root, from a line "
        "that is nearly continuous to a jump far larger than the line's rise over the interval."
    )
