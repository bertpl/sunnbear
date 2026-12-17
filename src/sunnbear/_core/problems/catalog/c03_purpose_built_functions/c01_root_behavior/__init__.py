"""This category holds formulas built around how a function behaves at its roots."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_asymmetric_root, c02_many_asymmetric_roots, c03_discontinuous_root, c04_flat_roots


class RootBehavior(FormulaCategory):
    """`RootBehavior` is the category of formulas built around how a function behaves at its roots."""

    number = (3, 1)
    name = "Root behavior"
    description = (
        "Functions built around how they behave at their roots. Some have roots whose 2 sides differ in slope or in "
        "power. Others have roots that are flat on both sides. Still others are built around a jump where they "
        "cross 0."
    )
