"""This category holds the polylogarithm and the functions related to it."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_clausen_function


class PolylogarithmAndRelatedFunctions(FormulaCategory):
    """`PolylogarithmAndRelatedFunctions` is the category of the polylogarithm and the functions related to it."""

    number = (2, 7, 10)
    name = "Polylogarithm and related functions"
    description = (
        r"The Clausen function, the imaginary part of the polylogarithm on the unit circle: a wave whose shape lies "
        r"between a sawtooth and a sine, with roots that are alternately steep and gentle."
    )
