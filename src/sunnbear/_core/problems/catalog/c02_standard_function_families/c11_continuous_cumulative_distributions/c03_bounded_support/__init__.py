"""This category holds the CDFs of the probability distributions whose support is bounded, or which are periodic."""

from sunnbear._core.problems.core import FormulaCategory


class BoundedSupportCDFs(FormulaCategory):
    """`BoundedSupportCDFs` is the category of the CDFs of the distributions with a bounded support or a period."""

    number = (2, 11, 3)
    name = "Bounded support"
    description = "CDFs of distributions defined on a bounded support, and of periodic distributions."
