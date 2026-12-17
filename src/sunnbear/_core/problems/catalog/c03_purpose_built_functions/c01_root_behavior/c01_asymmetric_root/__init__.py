"""This category holds functions with 1 root whose 2 sides differ, in slope or in power.

In every formula, ``c`` shifts x. In every formula except `XDependentSplitPowerLinear`, only the parameters set how far
the 2 sides of the root differ.

`XDependentSplitPowerLinear` raises the line ``x - c`` to one power below its root and to another above it.
The 2 powers change along the interval, each the reciprocal of the other, so ``c``, which moves the root, also sets how
far the 2 sides of the root differ.

When the parameters of `SplitSlopeLinear` and `SplitPowerLinear` are near 0, the function is nearly a straight line, so
the recipes of these 2 formulas reach down to the smallest parameter value at which candidate validation does not reject
the function as linear.

The recipes of `SplitPowerSerpentine` stay away from a straight line, because the power right of the root is well
above 1 in all of them.

In every formula except `XDependentSplitPowerLinear`, the larger slope or power lies right of the root. The other
orientation gives the mirror image, with x, f and ``c`` negated, so the formulas leave it out. In
`XDependentSplitPowerLinear`, the sign of ``c`` decides which side has the larger power.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_split_slope_linear,
    f02_split_power_linear,
    f03_split_power_serpentine,
    f04_x_dependent_split_power_linear,
)


class AsymmetricRoot(FormulaCategory):
    """`AsymmetricRoot` is the category of functions with 1 root whose 2 sides differ, in slope or in power."""

    number = (3, 1, 1)
    name = "Asymmetric root"
    description = (
        "Functions with 1 root whose 2 sides differ: a line whose slope changes at the root, a power whose exponent "
        "changes there, and a curve whose root lies between 2 extrema, with a different power on each side of the "
        "root. The line and the power range from nearly a straight line to a root with a flat or steep side. Another "
        "function raises a line to powers that change along the interval, so that where the root lies decides which "
        "of its sides is flat and which steep."
    )
