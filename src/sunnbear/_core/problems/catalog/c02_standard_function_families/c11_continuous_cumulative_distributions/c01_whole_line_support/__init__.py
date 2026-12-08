"""This category holds the CDFs of the probability distributions whose support is the whole real line.

Each formula's recipes come in 4 kinds, which `helpers.py` describes: nearly straight, body, tail and step. A symmetric
distribution takes the root left of its median only, because the right half gives the mirror images.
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
