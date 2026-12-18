"""This category holds sines with many roots that are not simple.

A root is simple when the function crosses 0 there with the same finite slope, other than 0, on both sides.

At the roots of these formulas the function does not: each root is flat, steep or different on its 2 sides. The only
exception is a root at ``x = 0`` of a formula that raises its sine to powers that depend on x, because those powers are
1 there.

The formulas of this category have many roots, which sets it apart from the neighboring categories, whose formulas are
mostly built around a single root.

Most formulas build on ``g = sin(0.5*pi*n*x - c)`` on ``[-1, 1]``, with an odd ``n`` of at least 3:

- with the factor ``0.5*pi``, the interval holds ``n`` roots and both bounds lie on extrema at ``c = 0``, and the
  function has opposite signs at the 2 bounds for every ``c`` between ``-pi/2`` and ``pi/2``;
- ``n = 1`` gives a single root, which the neighboring categories cover.

These formulas fix the interval and let ``n`` set the frequency, whereas `Sine` sweeps its interval. Both forms give
the same test problems, and the integer ``n`` equals the number of roots.

`XDependentSignedPowerSine` raises ``g`` to a power that grows with x, so its roots go from steep to flat along the
interval.

`XDependentSplitPowerSine` raises the negative half-waves of ``g`` to a power that grows with x and the positive ones
to its reciprocal, so each root has a steep side and a flat side, which swap at ``x = 0``.

`SignedPowerTopologistsSine` builds on the topologist's sine ``sin(1/x - c)``, whose roots accumulate at ``x = 0``.
The formula raises the sine to a power ``p``, which makes every root steep below ``p = 1`` and flat above it. The
interval ends at the ``k``-th maximum of the sine, counted from the right.

The ``k`` of `SignedPowerTopologistsSine` is the index of a maximum, whereas the other formulas' ``n`` counts roots.

In `SplitSlopeSine` and `SplitPowerSine`, ``g`` alternates between rising and falling roots, so the larger slope or
power lies right of the rising roots and left of the falling ones.

Putting the larger slope or power left of the rising roots and right of the falling ones gives the mirror image, with
x, f and ``c`` negated, so the formulas leave it out.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_split_slope_sine,
    f02_split_power_sine,
    f03_x_dependent_signed_power_sine,
    f04_x_dependent_split_power_sine,
    f05_signed_power_topologist_s_sine,
)


class ManyNonSimpleRoots(FormulaCategory):
    """`ManyNonSimpleRoots` is the category of sines with many roots that are flat or steep, or whose 2 sides differ."""

    number = (3, 1, 2)
    name = "Many non-simple roots"
    description = (
        "Sines with several roots in the interval, nearly all of them flat, steep or different on their 2 sides. Some "
        "formulas scale up the positive half-waves, or raise them to a different power from the negative ones. "
        "Another formula raises the whole sine to a power that grows along the interval, so that its roots go from "
        "steep to flat. Another one raises its negative half-waves to that power and its positive ones to the "
        "reciprocal, so that each root has a steep side and a flat side. A last one takes the topologist's sine, "
        "whose roots accumulate at x = 0, and raises it to a power, which makes all its roots steep or all of them "
        "flat."
    )
