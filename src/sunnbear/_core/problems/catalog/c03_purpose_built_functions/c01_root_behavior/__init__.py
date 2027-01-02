"""This category holds formulas built around how a function behaves at its roots."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_asymmetric_root,
    c02_many_non_simple_roots,
    c03_discontinuous_root,
    c04_flat_roots,
    c06_irregular_root,
)


class RootBehavior(FormulaCategory):
    """`RootBehavior` is the category of formulas built around how a function behaves at its roots."""

    number = (3, 1)
    name = "Root behavior"
    description = "Functions built around how they behave at their roots."
