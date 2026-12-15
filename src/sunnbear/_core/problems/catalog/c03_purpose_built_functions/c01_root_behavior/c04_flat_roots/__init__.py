"""This category holds functions whose roots are flat, alike on both sides.

Close to a flat root, the function is closer to 0 than any line through the root with a nonzero slope.

Each formula raises a function that crosses 0 with a nonzero slope to a power ``p``, with its sign kept. The larger
``p`` is, the flatter the roots are.

A root whose 2 sides differ belongs to the category `AsymmetricRoot` or `ManyAsymmetricRoots`, even if 1 of its sides is
flat.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_signed_power_tanh, f02_sawtooth_power


class FlatRoots(FormulaCategory):
    """`FlatRoots` is the category of functions whose roots are flat, alike on both sides."""

    number = (3, 1, 4)
    name = "Flat roots"
    description = (
        "Functions that are flat at 1 or more roots, alike on both sides of each root: a curve with 1 root that levels "
        "off on both sides, and a sawtooth raised to a power, with a root on many of its teeth."
    )
