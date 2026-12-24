"""This category holds the CDFs of the probability distributions whose support is the whole real line.

The docstring of the `helpers` module describes the kinds of each formula's recipes, and its
`SYMMETRIC_DISTRIBUTION_NOTE` why a symmetric distribution's recipes put the root left of its median only.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_normal_cdf,
    f02_student_s_t_cdf,
    f03_cauchy_cdf,
    f04_logistic_cdf,
    f05_laplace_cdf,
    f06_gumbel_cdf,
    f07_generalized_normal_cdf,
    f08_skew_normal_cdf,
    f09_exponentially_modified_gaussian_cdf,
)


class WholeLineSupportCDFs(FormulaCategory):
    """`WholeLineSupportCDFs` is the category of the CDFs of the distributions whose support is the whole real line."""

    number = (2, 8, 1)
    name = "CDF - whole-line support"
    description = (
        "CDFs of distributions defined on the whole real line, with the root close to the origin or in a tail, on "
        "intervals from nearly straight stretches of the CDF to intervals so wide that most of the CDFs look like a "
        "step."
    )
