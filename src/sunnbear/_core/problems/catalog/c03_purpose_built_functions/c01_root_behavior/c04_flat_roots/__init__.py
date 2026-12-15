"""This category holds functions whose roots are flat: the function leaves 0 slower than a line, alike on both sides.

Each formula raises a function that crosses 0 with a nonzero slope to a power ``p``, with its sign kept. The larger
``p`` is, the flatter the roots are.

A root whose 2 sides differ belongs to the category `AsymmetricRoot` or `ManyAsymmetricRoots`, also where 1 of its
sides is flat.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_signed_power_tanh, f02_sawtooth_power


class FlatRoots(FormulaCategory):
    """`FlatRoots` is the category of functions whose roots are flat, alike on both sides."""

    number = (3, 1, 4)
    name = "Flat roots"
    description = (
        "Functions with 1 or more roots at which they are flat, alike on both sides of each root: a root between 2 "
        "flat ends, and the roots on the teeth of a sawtooth that is raised to a power."
    )
