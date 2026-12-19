"""This category holds functions whose values span many orders of magnitude over the interval."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_double_exponential,
    f02_signed_power_exponential,
    f03_self_power_function,
    f04_line_times_exponential,
)


class HighDynamicRange(FormulaCategory):
    """`HighDynamicRange` is the category of functions whose values span many orders of magnitude."""

    number = (3, 2, 1)
    name = "High dynamic range"
    description = (
        "Functions whose values span many orders of magnitude over the interval, such as an exponential of an "
        "exponential."
    )
