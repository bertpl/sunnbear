"""This category holds the probability densities whose support is the half-line ``y > 0``.

Each formula takes the root at ``r > 0``, and its recipes split on where the lower bound lies: on the support's end,
``d1 = 1``, or inside the support, ``d1 < 1``. A bound on the end is valid only where the density has no pole there.

``c`` shifts the density, but where the shift would move the support's end toward the lower bound, for ``c > 0``, the
formulas stretch x about the end instead (`EffectOfC.SHIFTS_X_DOMAIN_AWARE`), so the end never comes closer to the
lower bound than at ``c = 0``.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_gamma_density,
    f02_chi_squared_density,
    f03_log_normal_density,
    f04_weibull_density,
    f05_f_density,
    f06_inverse_gaussian_density,
    f07_inverse_gamma_density,
    f08_log_logistic_density,
    f09_chi_density,
)


class HalfLineSupport(FormulaCategory):
    """`HalfLineSupport` is the category of the probability densities whose support is a half-line."""

    number = (2, 10, 2)
    name = "Half-line support"
    description = (
        "Densities defined on a half-line, with the root inside the support and the lower bound on the support's end "
        "or inside the support."
    )
