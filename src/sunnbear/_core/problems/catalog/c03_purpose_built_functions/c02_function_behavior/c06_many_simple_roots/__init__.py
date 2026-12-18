"""This category holds functions with many simple roots in the interval.

A root is simple when the function crosses 0 there with the same finite slope, other than 0, on both sides. Formulas
with many roots at which the slope is 0, infinite, or different on the 2 sides belong to "Many non-simple roots" of
"Root behavior".
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_generalized_topologist_s_sine


class ManySimpleRoots(FormulaCategory):
    """`ManySimpleRoots` is the category of functions with many simple roots in the interval."""

    number = (3, 2, 6)
    name = "Many simple roots"
    description = "Functions with many simple roots in the interval, so that a solver can end at any of them."
