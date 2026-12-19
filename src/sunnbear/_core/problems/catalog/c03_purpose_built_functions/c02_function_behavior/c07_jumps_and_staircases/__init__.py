"""This category holds functions that jump between their pieces, such as a staircase."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_line_times_stepped_exponential


class JumpsAndStaircases(FormulaCategory):
    """`JumpsAndStaircases` is the category of functions that jump between their pieces."""

    number = (3, 2, 7)
    name = "Jumps and staircases"
    description = (
        "Functions that jump from one piece to the next at x-values other than their roots, such as a staircase."
    )
