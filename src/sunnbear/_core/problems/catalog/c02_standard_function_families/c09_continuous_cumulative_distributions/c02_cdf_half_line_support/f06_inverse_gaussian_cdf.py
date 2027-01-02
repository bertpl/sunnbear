"""This formula is the inverse Gaussian CDF minus its value at the root, ``F(u) - F(r)``, with mean 1."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_DIFFERENCE_NOTE,
    CDF_SUPPORT_END_NOTE,
    INTERVAL_AROUND_ROOT_LATEX,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    CDFParamConditions,
    CDFSupportEndParamConditions,
    check_distribution_param_tuple_validity,
    interval_around_root,
)
from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    HALF_LINE_POSITION_LATEX,
    shifted_or_stretched_position_and_offsets,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import (
    inverse_gaussian_cdf,
    inverse_gaussian_cdf_complement,
    inverse_gaussian_cdf_difference,
    inverse_gaussian_log_normalized_density,
)

from .helpers import (
    HARDER_FURTHER_OUT_REMARK,
    HARDER_WHEN_WIDER_OR_STEEPER_REMARK,
    HalfLineRecipeSpec,
    half_line_recipes,
)


class InverseGaussianCDFParamConditions(ParamConditionsEnum):
    """`InverseGaussianCDFParamConditions` holds the conditions on the parameters of `InverseGaussianCDF`."""

    LAMBDA_IS_POSITIVE = r"$\param{lambda_} > 0$"


class InverseGaussianCDF(Formula):
    """`InverseGaussianCDF` is ``F(u) - F(r)``, with ``F`` the CDF of the inverse Gaussian distribution with mean 1.

    ``F(u) = Phi(z1) + exp(2*lambda)*Phi(-z2)``, with ``Phi`` the standard normal CDF, ``z1 = sqrt(lambda/u)*(u - 1)``
    and ``z2 = sqrt(lambda/u)*(u + 1)``; ``lambda_`` is the shape. The docstring of the category "Continuous cumulative
    distributions" describes the form and the other parameters.
    """

    number = (2, 9, 2, 6)
    name = "Inverse Gaussian CDF"
    stable_id = "t2tza2k7"
    param_names = ("lambda_", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (InverseGaussianCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, lambda_: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `inverse_gaussian_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return inverse_gaussian_cdf_difference(u, offset, r, lambda_)
        elif u <= 0.0:
            return -inverse_gaussian_cdf(r, lambda_)
        else:
            return inverse_gaussian_cdf_complement(r, lambda_)

    def interval_bounds(self, lambda_: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of the module `helpers`; the step recipe's large ``lambda_`` needs a fine ``r`` step."""
        lambda_axis = ParamAxis("lambda_", -1.5, 2.0, 0.05, ParamNotation.POW10)
        return half_line_recipes(
            body=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("lambda_", -1.5, 1.0, 0.25, ParamNotation.POW10),),
                log10_range_of_r=(-1.5, 0.6),
                n_tuples=30,
                log10_step_of_r=0.3,
                remark="The hardest test problems have their root far out in the left tail.",
            ),
            lower_tail=HalfLineRecipeSpec(
                shape_axes=(lambda_axis,),
                log10_range_of_r=(-3.0, -0.2),
                n_tuples=100,
                remark=HARDER_FURTHER_OUT_REMARK,
            ),
            upper_tail=HalfLineRecipeSpec(shape_axes=(lambda_axis,), log10_range_of_r=(0.1, 3.0), n_tuples=100),
            step=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("lambda_", 2.0, 4.0, 0.05, ParamNotation.POW10),),
                log10_range_of_r=(-0.15, 0.1),
                n_tuples=121,
                log10_step_of_r=0.005,
                remark=HARDER_WHEN_WIDER_OR_STEEPER_REMARK,
            ),
        )

    def check_param_tuple_validity(self, lambda_: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = InverseGaussianCDFParamConditions
        if not lambda_ > 0.0:
            return ParamTupleValidity.new_invalid(conditions.LAMBDA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (lambda_, r, d1, d2),
                interval=self.interval_bounds(lambda_, r, d1, d2),
                is_cdf=True,
                log_density_at_root=inverse_gaussian_log_normalized_density(r, lambda_),
                support=(0.0, math.inf),
            )

    test_cases = (
        FormulaTestCase.value(params={"lambda_": 2.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),
        # at lambda = 1/2, F(1) - F(1/2) = Phi(0) + e*Phi(-sqrt(2)) - Phi(-1/2) - e*Phi(-3/2), at c = -1: u = x - c
        FormulaTestCase.value(
            params={"lambda_": 0.5, "r": 0.5, "d1": 0.5, "d2": 2.0},
            x=0.0,
            c=-1.0,
            expected=(
                0.5 * math.erfc(0.0)
                + 0.5 * math.e * math.erfc(1.0)
                - 0.5 * math.erfc(0.5 * math.sqrt(0.5))
                - 0.5 * math.e * math.erfc(1.5 * math.sqrt(0.5))
            ),
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"lambda_": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # lambda <= 0
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),  # the lower bound below 0
        # the density at the root below 2^-1000
        FormulaTestCase.invalid(params={"lambda_": 1000.0, "r": 10.0, "d1": 0.1, "d2": 0.1}),
        FormulaTestCase.invalid(params={"lambda_": 2.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"lambda_": 2.0, "r": 1.5, "d1": 1e-20, "d2": 1.0}),
        # f is about 6*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"lambda_": 300.0, "r": 6.43, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"lambda_": 1.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class InverseGaussianCDFPresentation(FormulaPresentation, formula=InverseGaussianCDF):
    """This class declares what a reader sees of `InverseGaussianCDF`."""

    param_presentations = (
        ParamPresentation(
            "lambda_",
            latex_symbol=r"\lambda",
            meaning=(
                "The shape, with the mean at 1: a rise next to the support's end and a long tail for a small value, a "
                "nearly normal rise around 1 for a large one."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\Phi\left(\sqrt{\frac{\param{lambda_}}{\x}} (\x - 1)\right) + e^{2 \param{lambda_}} "
            r"\Phi\left(-\sqrt{\frac{\param{lambda_}}{\x}} (\x + 1)\right)",
        ),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The inverse Gaussian CDF, which is flat to all orders at the support's end, and skewed with a long tail or "
        "nearly normal, depending on its shape parameter, shifted down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the inverse Gaussian distribution with mean 1, with $\Phi$ the CDF of the standard "
        r"normal distribution. The 2nd term of $\fn{F}$ is computed with the Mills ratio $\Phi(-z) / \Phi'(z)$, so "
        r"that $e^{2 \param{lambda_}}$ does not overflow.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        CDF_SUPPORT_END_NOTE,
    )
    effect_of_c = ShiftsOrStretchesX()
