"""This category holds functions whose roots are equally flat on both sides.

Close to a flat root, the function is closer to 0 than any line through the root with a nonzero slope.

Each formula starts from a function that crosses 0 with a nonzero slope. It raises the absolute value of that function
to a power ``p``, and keeps the function's sign. The larger ``p`` is, the flatter the roots are.

A root whose 2 sides differ belongs to the category `AsymmetricRoot` or `ManyAsymmetricRoots`, even if 1 of its sides is
flat.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_signed_power_tanh, f02_sawtooth_power


class FlatRoots(FormulaCategory):
    """`FlatRoots` is the category of functions whose roots are equally flat on both sides."""

    number = (3, 1, 4)
    name = "Flat roots"
    description = (
        "Functions with 1 or more roots that are equally flat on both sides: a curve that has 1 root and is flat again "
        "farther out on both sides, and a sawtooth raised to a power, with a root on many of its teeth."
    )
