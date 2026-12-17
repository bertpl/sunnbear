"""This category holds sines with many roots that are not simple.

A root is simple when the function crosses 0 there with a finite slope other than 0. At the roots of these formulas it
does not: each root is flat, steep or different on its 2 sides. The only exception is a root of
`SineWithXDependentPower` at ``x = 0``, where its power is exactly 1. The many roots set the category apart from its
neighbors, whose formulas have 1 root, except `SawtoothPower` of "Flat roots".

The formulas build on ``g = sin(0.5*pi*n*x - c)`` on ``[-1, 1]``, with an odd ``n`` of at least 3:

- with the factor ``0.5*pi``, the interval holds ``n`` roots and both bounds lie on extrema at ``c = 0``, and the
  function has opposite signs at the 2 bounds for every ``c`` between ``-pi/2`` and ``pi/2``;
- ``n = 1`` gives a single root, which the categories of 1 root cover.

The interval stays fixed and ``n`` sets the frequency, whereas `Sine` sweeps its interval. Both forms give the
same test problems, and the integer ``n`` equals the number of roots.

`SineWithXDependentPower` raises ``g`` to a power that grows with x, so its roots go from steep to flat along the
interval.

In `SplitSlopeSine` and `SplitPowerSine`, ``g`` alternates between rising and falling roots, so the larger slope or
power lies right of the rising roots and left of the falling ones. The other orientation gives the mirror image, with
x, f and ``c`` negated, so the formulas leave it out.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_split_slope_sine, f02_split_power_sine, f03_sine_with_x_dependent_power


class ManyNonSimpleRoots(FormulaCategory):
    """`ManyNonSimpleRoots` is the category of sines with many roots that are flat, steep or different on each side."""

    number = (3, 1, 2)
    name = "Many non-simple roots"
    description = (
        "Sines with several roots in the interval, nearly all of them flat, steep or different on their 2 sides: the "
        "positive half-waves are scaled up, or raised to a different power from the negative ones, or the whole sine "
        "is raised to a power that grows along the interval, so that its roots go from steep to flat."
    )
