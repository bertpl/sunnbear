"""This formula is the Gaussian error linear unit minus its value at the root, ``GELU(x - c - x0) - GELU(-x0)``."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamConditionsEnum, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import normal_cdf, normal_cdf_difference

from .helpers import EASIER_FURTHER_OUT_REMARK, HARDER_WHEN_WIDER_TO_THE_LEFT_REMARK, activation_recipes


class GaussianErrorLinearUnitParamConditions(ParamConditionsEnum):
    """`GaussianErrorLinearUnitParamConditions` holds the conditions on the parameters of `GaussianErrorLinearUnit`."""

    A_IS_NEGATIVE_AND_B_IS_POSITIVE = r"$\param{a} < 0 < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f(\param{a}, 0)$ and $f(\param{b}, 0)$ have opposite signs, so that the interval leaves out the 2nd "
        r"root that the function has for $\param{x0} > 0$"
    )


class GaussianErrorLinearUnit(Formula):
    """`GaussianErrorLinearUnit` is ``GELU(x - c - x0) - GELU(-x0)``, ``GELU(y) = y*Phi(y)``, on ``[a, b]``.

    ``Phi`` is the CDF and ``phi`` the density of the standard normal distribution. GELU is a line ``y`` on the right,
    has a minimum of -0.170 at ``y = -0.752``, and approaches 0 from below on the left, as ``y*phi(y)``, a Gaussian
    tail.

    - ``x0`` is the location of GELU's origin, relative to the root. For ``x0 < 0`` the root lies on the rising part,
      toward the line. For ``x0 > 0`` the level ``GELU(-x0)`` is negative, so the function has a 2nd root: between the
      minimum and the origin when the root lies left of the minimum, and left of the minimum otherwise. A tuple is valid
      only when, at ``c = 0``, its interval leaves that 2nd root out.
    - ``a`` and ``b`` are the bounds of the interval.

    ``c`` shifts x, so the root lies at ``x = c``.

    With ``u = x - c`` and ``y_root = -x0``, the function is computed as
    ``u*Phi(y_root + u) + y_root*(Phi(y_root + u) - Phi(y_root))``, which equals ``GELU(u - x0) - GELU(-x0)``; the
    difference of the 2 values of ``Phi`` comes from `normal_cdf_difference`, without cancellation next to the root.

    References:
        - Hendrycks, D. and Gimpel, K. (2016). Gaussian error linear units (GELUs). arXiv preprint 1606.08415.
          https://doi.org/10.48550/arXiv.1606.08415
    """

    number = (2, 11, 1)
    name = "Gaussian error linear unit"
    stable_id = "hxoaplx2"
    param_names = ("x0", "a", "b")
    param_conditions = (GaussianErrorLinearUnitParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, x0: float, a: float, b: float) -> float:
        """Evaluate ``GELU(u - x0) - GELU(-x0)``, with ``u = x - c``, without cancellation next to the root."""
        u = x - c
        y_root = -x0
        return u * normal_cdf(y_root + u) + y_root * normal_cdf_difference(u, y_root)

    def interval_bounds(self, x0: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 3 recipes of `activation_recipes`, with the root left of the origin ending at ``x0 = 10^1.5``.

        From ``x0 = 10^1.6`` on, the level ``GELU(-x0)`` underflows to 0 and validation rejects every candidate. The
        last ``x0`` with valid candidates is ``10^1.55``; the recipe ends 1 step below it, at the rounder exponent 1.5.

        These recipes set their own tuple count, instead of the default of `activation_recipes`:

        - The recipe with the root right of the origin holds more tuples, because the benchmark suites pick its
          candidates far more often than a random draw within each difficulty bin would.
        - The recipe with the root left of the origin holds fewer tuples, to limit the size of the catalog.
        """
        return activation_recipes(
            highest_log10_x0_left_of_origin=1.5,
            n_tuples_right_of_origin=375,
            n_tuples_left_of_origin=120,
            remarks=(
                EASIER_FURTHER_OUT_REMARK,
                "Test problems get harder further out in the left tail.",
                HARDER_WHEN_WIDER_TO_THE_LEFT_REMARK,
            ),
        )

    def check_param_tuple_validity(self, x0: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GaussianErrorLinearUnitParamConditions
        if not a < 0.0 < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_NEGATIVE_AND_B_IS_POSITIVE)
        elif not self._has_opposite_signs_at_bounds(x0, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"x0": -1.0, "a": -1.0, "b": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root, at c
        FormulaTestCase.value(params={"x0": 2.0, "a": -1.0, "b": 1.0}, x=0.5, c=0.5, expected=0.0),
        # GELU(1) - GELU(0) = Phi(1)
        FormulaTestCase.value(
            params={"x0": 0.0, "a": -1.0, "b": 2.0}, x=1.0, c=0.0, expected=0.5 * math.erfc(-math.sqrt(0.5)), rtol=1e-14
        ),
        # GELU(-3) - GELU(-1), with x0 = 1 and x - c = -2
        FormulaTestCase.value(
            params={"x0": 1.0, "a": -3.0, "b": 0.1},
            x=-1.5,
            c=0.5,
            expected=-3.0 * 0.5 * math.erfc(3.0 * math.sqrt(0.5)) + 0.5 * math.erfc(math.sqrt(0.5)),
            rtol=1e-12,
        ),
        FormulaTestCase.invalid(params={"x0": 0.0, "a": 0.0, "b": 1.0}),
        # x0 = 1: the 2nd root lies at about x = 0.46, inside [-1, 2]
        FormulaTestCase.invalid(params={"x0": 1.0, "a": -1.0, "b": 2.0}),
        FormulaTestCase.interval_bounds(params={"x0": 0.0, "a": -2.0, "b": 5.0}, expected=(-2.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GaussianErrorLinearUnitPresentation(FormulaPresentation, formula=GaussianErrorLinearUnit):
    """This class declares what a reader sees of `GaussianErrorLinearUnit`."""

    param_presentations = (
        ParamPresentation(
            "x0", latex_symbol="x_0", meaning="The location of the origin of GELU, relative to the root."
        ),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = ((r"\fn{\mathrm{GELU}}(\x)", r"\x \normalcdf{\x}"),)
    expression = r"\fn{\mathrm{GELU}}(\x - \c - \param{x0}) - \fn{\mathrm{GELU}}(-\param{x0})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"The Gaussian error linear unit, a line on the right and a Gaussian tail with a shallow minimum on the "
        r"left, with the root on the line, in the tail or at the origin."
    )
    notes = (
        r"With $u = \x - \c$ and $y_r = -\param{x0}$, $f$ is computed as $$u \normalcdf{y_r + u} + y_r "
        r"\left(\normalcdf{y_r + u} - \normalcdf{y_r}\right).$$ Subtracting the 2 values of $\fn{\mathrm{GELU}}$ would "
        r"lose every digit next to the root.",
        r"Next to the root, $\normalcdf{y_r + u}$ and $\normalcdf{y_r}$ are nearly equal, and subtracting them would "
        r"lose every digit. Their difference is computed in 1 of 2 ways.",
        r"Where $|u| (|y_r| + |u|) \le 1$, it is the integral of the normal density over $[y_r, y_r + u]$, by a "
        r"12-point Gauss-Legendre quadrature.",
        r"Elsewhere, it is the difference of 2 tail probabilities, at $y_r$ and at $y_r + u$. The tail probability at "
        r"$\x$ is $\normalcdf{\x}$ for a negative $y_r$, and $1 - \normalcdf{\x}$ for a positive one. Those 2 values "
        r"then differ enough that little precision is lost.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
