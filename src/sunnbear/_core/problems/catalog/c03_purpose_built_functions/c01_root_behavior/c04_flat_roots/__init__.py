"""This category holds functions whose roots are flat on both sides.

Close to a flat root, the function is closer to 0 than any line through the root with a nonzero slope.

Each formula starts from a function that crosses 0 with a nonzero slope. It raises the absolute value of that function
to a power, and keeps the function's sign. The larger the power is, the flatter the roots are. The power is either a
parameter ``p`` or grows toward the root.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_signed_power_tanh, f02_sawtooth_power, f03_split_growing_power


class FlatRoots(FormulaCategory):
    """`FlatRoots` is the category of functions whose roots are flat on both sides."""

    number = (3, 1, 4)
    name = "Flat roots"
    description = (
        "Functions with 1 or more roots that are flat on both sides. One is a curve that has 1 root and is flat again "
        "farther out on both sides. Another is a sawtooth raised to a power, with a root on many of its teeth. A third "
        "is nearly a straight line that flattens out around its root, because it is raised to a power that grows "
        "toward the root."
    )
