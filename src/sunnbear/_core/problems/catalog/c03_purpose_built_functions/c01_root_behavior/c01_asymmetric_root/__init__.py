"""This category holds functions with 1 root whose 2 sides differ, in slope or in power.

Each formula is a function of ``g``, which is ``x`` shifted by a multiple of ``c``, and its parameters set how far its 2
sides differ.

Near 0, the parameters of `SplitSlopeLinear` and `SplitPowerLinear` give a function that is nearly a straight line, so
their recipes reach down to the smallest value at which candidate validation does not reject the function as linear.
`SplitPowerSerpentine` has an extremum on each side of its root, and is never close to a straight line.

The larger slope or power lies where ``g`` is positive. The other orientation gives the mirror image, with x, f and
``c`` negated, so the formulas leave it out.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_split_slope_linear, f02_split_power_linear, f03_split_power_serpentine


class AsymmetricRoot(FormulaCategory):
    """`AsymmetricRoot` is the category of functions with 1 root whose 2 sides differ, in slope or in power."""

    number = (3, 1, 1)
    name = "Asymmetric root"
    description = (
        "Functions with 1 root whose 2 sides differ: a line whose slope changes at the root, a power whose exponent "
        "changes there, and a curve with such a root between a minimum and a maximum. The first 2 reach from nearly a "
        "straight line to a root with a flat or steep side."
    )
