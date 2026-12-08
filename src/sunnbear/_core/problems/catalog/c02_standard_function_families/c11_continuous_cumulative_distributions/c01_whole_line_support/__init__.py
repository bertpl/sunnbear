"""This category holds the CDFs of the probability distributions whose support is the whole real line.

The docstring of the `helpers` module describes the kinds of each formula's recipes, and its
`SYMMETRIC_DISTRIBUTION_NOTE` why a symmetric distribution's recipes put the root left of its median only.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_normal_cdf


class WholeLineSupportCDFs(FormulaCategory):
    """`WholeLineSupportCDFs` is the category of the CDFs of the distributions whose support is the whole real line."""

    number = (2, 11, 1)
    name = "Whole-line support"
    description = (
        "CDFs of distributions defined on the whole real line, with the root close to the origin or in a tail, on "
        "intervals from nearly straight stretches of the CDF to intervals so wide that the CDF looks like a step."
    )
