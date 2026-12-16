"""This category holds functions built to rise and fall repeatedly, away from their root as well as next to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_line_with_ripples


class NonMonotonic(FormulaCategory):
    """`NonMonotonic` is the category of functions built to rise and fall repeatedly between the interval's bounds."""

    number = (3, 2, 4)
    name = "Non-monotonic"
    description = (
        "Functions built to rise and fall repeatedly between the interval's bounds, so a larger value does not mean "
        "that x lies farther from the root. At the weakest setting of its parameters, such a function can still be "
        "monotonic."
    )
