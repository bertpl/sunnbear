"""This category holds the CDFs of the probability distributions whose support is bounded, or which live on a circle.

The docstring of the `helpers` module describes the 2 kinds of distributions, how each takes its root and interval,
and the kinds of their recipes.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_beta_cdf, f02_von_mises_cdf, f03_logit_normal_cdf, f04_irwin_hall_cdf, f05_wrapped_cauchy_cdf


class BoundedSupportCDFs(FormulaCategory):
    """`BoundedSupportCDFs` is the category of the CDFs of the distributions with a bounded support or a period."""

    number = (2, 8, 3)
    name = "CDF - bounded support"
    description = (
        "CDFs of distributions defined on a bounded support or on a circle; a CDF on the circle is not continued "
        "periodically. The root lies in the bulk or in a tail, on intervals from nearly straight stretches of the CDF "
        "to intervals so wide that the CDF looks like a step."
    )
