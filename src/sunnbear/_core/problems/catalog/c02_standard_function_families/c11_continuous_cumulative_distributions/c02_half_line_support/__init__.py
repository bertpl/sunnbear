"""This category holds the CDFs of the probability distributions whose support is a half-line."""

from sunnbear._core.problems.core import FormulaCategory


class HalfLineSupportCDFs(FormulaCategory):
    """`HalfLineSupportCDFs` is the category of the CDFs of the distributions whose support is a half-line."""

    number = (2, 11, 2)
    name = "Half-line support"
    description = "CDFs of distributions defined on a half-line, with the root inside the support."
