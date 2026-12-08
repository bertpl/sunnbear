"""This category holds the CDFs of the probability distributions whose support is the whole real line.

Each formula's recipes come in the kinds that the docstring of the `helpers` module describes. The recipes of a
symmetric distribution put the root left of its median only, because a root right of the median gives the mirror images
of the same test problems.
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
