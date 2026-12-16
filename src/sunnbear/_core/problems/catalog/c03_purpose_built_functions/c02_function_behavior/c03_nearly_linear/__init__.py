"""This category holds functions built to stay close to a straight line over the whole interval."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_line_with_curved_ends


class NearlyLinear(FormulaCategory):
    """`NearlyLinear` is the category of functions built to stay close to a straight line over the whole interval."""

    number = (3, 2, 3)
    name = "Nearly linear"
    description = (
        "Functions that deviate from a straight line by an amount that a parameter sets, from barely measurable to "
        "clearly visible. Most of them give easy test problems."
    )
