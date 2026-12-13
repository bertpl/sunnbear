"""This category holds sines whose roots are asymmetric: their 2 sides differ, in slope or in power.

Both formulas are a function of ``g = sin(0.5*pi*n*x - c)`` on ``[-1, 1]``, with an odd ``n`` of at least 3:

- with the factor ``0.5*pi``, the interval holds ``n`` roots and both bounds lie on extrema at ``c = 0``, and the
  function has opposite signs at the 2 bounds for every ``c`` between ``-pi/2`` and ``pi/2``;
- ``n = 1`` gives 1 root, which the leaf of a single asymmetric root covers.

The interval stays fixed and ``n`` sets the frequency, where `Sine` (2.6.1) sweeps its interval instead: both forms give
the same test problems, and a whole ``n`` counts the roots directly.

``g`` alternates between rising and falling roots, so the larger slope or power lies right of the rising roots and left
of the falling ones. The other orientation gives the mirror image, with x, f and ``c`` negated, so the formulas leave it
out.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_split_slope_sine, f02_split_power_sine


class ManyAsymmetricRoots(FormulaCategory):
    """`ManyAsymmetricRoots` is the category of sines whose roots differ in slope or in power on their 2 sides."""

    number = (3, 1, 2)
    name = "Many asymmetric roots"
    description = (
        "Sines with several roots in the interval, each of whose 2 sides differ: the positive half-waves are "
        "stretched, or raised to another power than the negative ones."
    )
