"""This category holds formulas built around how a function behaves between or away from its roots or sign changes."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_high_dynamic_range,
    c02_noise,
    c03_nearly_linear,
    c04_non_monotonic,
    c05_flat_intervals,
    c06_many_simple_roots,
)


class FunctionBehavior(FormulaCategory):
    """`FunctionBehavior` is the category of formulas built around behavior between or away from the roots."""

    number = (3, 2)
    name = "Function behavior"
    description = (
        "Functions built around how they behave between or away from their roots or sign changes, such as values that "
        "span many orders of magnitude, noise, a small deviation from a straight line, ripples, flat intervals, or a "
        "sine that oscillates between many simple roots."
    )
