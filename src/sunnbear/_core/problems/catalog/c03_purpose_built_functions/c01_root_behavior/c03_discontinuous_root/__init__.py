"""This category holds functions that are built around 1 sign change at a jump.

Unlike `HeavisideStep`, which is constant on both sides of its jump, the formulas vary on both sides:

- `LineWithDiscontinuousRoot` is a line that jumps up where it crosses 0, and keeps its slope on both sides;
- `SelfRootFunction` falls steeply left of its jump and is extremely flat right of it. Its parameter ``z0`` can also
  move the root away from the jump, to a point where the function is smooth.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_line_with_discontinuous_root, f02_self_root_function


class DiscontinuousRoot(FormulaCategory):
    """`DiscontinuousRoot` is the category of functions built around 1 sign change at a jump."""

    number = (3, 1, 3)
    name = "Discontinuous root"
    description = (
        "Functions built around a sign change at a jump. One is a line that jumps up where it crosses 0, by anything "
        "from nearly 0 to far more than the line's rise over the interval. Another falls to a large negative value "
        "left of its jump and is extremely flat right of it; some of its test problems have their root at a smooth "
        "point instead."
    )
