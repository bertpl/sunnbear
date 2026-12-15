"""This category holds functions with 1 root whose 2 sides differ, in slope or in power.

Each formula is a function of ``g``, which is ``x`` shifted by a multiple of ``c``, and has parameters that set how far
its 2 sides differ.

When the parameters of `SplitSlopeLinear` and `SplitPowerLinear` are near 0, the function is nearly a straight line, so
the recipes of these 2 formulas reach down to the smallest parameter value at which candidate validation does not reject
the function as linear.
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
        "changes there, and a curve between 2 extrema with a different power on each side. The line and the power "
        "reach from nearly straight to a root with a flat or steep side."
    )
