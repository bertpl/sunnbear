"""This category holds formulas built around how a function behaves away from its roots."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_high_dynamic_range, c02_noise


class FunctionBehavior(FormulaCategory):
    """`FunctionBehavior` is the category of formulas built around how a function behaves away from its roots."""

    number = (3, 2)
    name = "Function behavior"
    description = (
        "Functions built around how they behave away from their roots, such as values that span many orders of "
        "magnitude, or noise."
    )
