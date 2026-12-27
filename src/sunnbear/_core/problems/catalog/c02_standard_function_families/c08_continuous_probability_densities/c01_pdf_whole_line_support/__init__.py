"""This category holds the densities whose support is the whole real line, at least at some parameter values.

At other parameter values, the support may have an end. The density falls to 0 at that end and is 0 past it, so an
interval may reach past the end, and ``c`` can shift every density of this category without stretching x.

Each formula takes the root on a flank of the density, and its recipes split on the distance from the root to the
bound on the side of the density's origin ``x = 0`` (``d2`` for a root left of 0, ``d1`` for a root right of 0), as a
multiple of ``|r|``: up to 1, the interval ends before the origin; above 1, it extends past the origin. For the
densities whose mode lies at the origin, the 2nd case puts the mode inside the interval at ``c = 0``.

A symmetric density takes the root on its left flank only, because its right flank gives the mirror images; the
skewed densities take the root on both flanks.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_normal_density,
    f02_student_s_t_density,
    f03_cauchy_density,
    f04_logistic_density,
    f05_laplace_density,
    f06_gumbel_density,
    f07_generalized_normal_density,
    f08_skew_normal_density,
    f09_exponentially_modified_gaussian_density,
    f10_generalized_extreme_value_density,
)


class WholeLineSupportPDFs(FormulaCategory):
    """`WholeLineSupportPDFs` is the category of the probability densities whose support can be the whole real line."""

    number = (2, 8, 1)
    name = "PDF - whole-line support"
    description = (
        "Densities defined on the whole real line, with the root on a flank and the interval before or past the "
        "density's origin."
    )
