"""This category holds functions with 1 root whose 2 sides differ, in slope or in power.

Both formulas are a function of ``g``, which is ``x`` shifted by a multiple of ``c``, on ``[-1, 1]``. Each formula's
parameters set how far its 2 sides differ: ``w`` is the slope ratio minus 1, and ``q_pos`` and ``q_neg`` are each
power minus 1.

A value near 0 gives a function that is nearly a straight line, so the recipes reach down to the smallest value at
which candidate validation does not reject the function as linear.

The larger slope or power lies where ``g`` is positive. The other orientation gives the mirror image, with x, f and
``c`` negated, so the formulas leave it out.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_split_slope_linear, f02_split_power_linear


class AsymmetricRoot(FormulaCategory):
    """`AsymmetricRoot` is the category of functions with 1 root whose 2 sides differ, in slope or in power."""

    number = (3, 1, 1)
    name = "Asymmetric root"
    description = (
        "Functions with 1 root whose 2 sides differ: a line whose slope changes at the root, and a power whose "
        "exponent changes there. Both reach from nearly a straight line to a root with a flat or steep side."
    )
