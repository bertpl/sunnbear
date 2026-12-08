"""This category holds the CDFs of the probability distributions whose support is the half-line ``y > 0``.

The docstring of the `helpers` module describes the kinds of each formula's recipes.

``c`` shifts the CDF along x. For ``c > 0``, a shift would move the support's end toward the interval's lower bound, so
the formulas instead stretch x about the support's end (`EffectOfC.SHIFTS_X_DOMAIN_AWARE`), as the densities of
category 2.10.2 do.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_gamma_cdf,
    f02_chi_squared_cdf,
    f03_log_normal_cdf,
    f04_weibull_cdf,
    f05_f_cdf,
    f06_inverse_gaussian_cdf,
    f07_inverse_gamma_cdf,
    f08_log_logistic_cdf,
    f09_chi_cdf,
)


class HalfLineSupportCDFs(FormulaCategory):
    """`HalfLineSupportCDFs` is the category of the CDFs of the distributions whose support is a half-line."""

    number = (2, 11, 2)
    name = "Half-line support"
    description = (
        "CDFs of distributions defined on a half-line, with the root in the CDF's rise or in a tail. The intervals "
        "range from about as wide as the root's distance to the support's end, up to so wide that the CDF looks like a "
        "step."
    )
