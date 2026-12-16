"""This category holds functions with 1 sign change, at a jump.

Its formula is a line that jumps up where it crosses 0, by 2 steps: one just left of the sign change and one just right
of it. Unlike `HeavisideStep`, which is constant on both sides of its jump, the formula keeps the line's slope on both
sides.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_line_with_discontinuous_root


class DiscontinuousRoot(FormulaCategory):
    """`DiscontinuousRoot` is the category of functions with 1 sign change, at a jump."""

    number = (3, 1, 3)
    name = "Discontinuous root"
    description = (
        "A line that jumps up where it crosses 0. The jump ranges from nearly 0, where the line is nearly continuous, "
        "to far larger than the line's rise over the interval, and can differ in size between its 2 sides."
    )
