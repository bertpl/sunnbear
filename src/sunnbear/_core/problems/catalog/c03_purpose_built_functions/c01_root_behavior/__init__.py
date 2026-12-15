"""This category holds formulas built around how a function behaves at its roots."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_asymmetric_root, c02_many_asymmetric_roots, c03_asymmetric_discontinuous_root


class RootBehavior(FormulaCategory):
    """`RootBehavior` is the category of formulas built around how a function behaves at its roots."""

    number = (3, 1)
    name = "Root behavior"
    description = (
        "Functions built around how they behave at their roots: a single root, a root between 2 extrema or the "
        "repeated roots of a sine, each with 2 sides that differ in slope or in power, and a line that jumps where it "
        "crosses 0."
    )
