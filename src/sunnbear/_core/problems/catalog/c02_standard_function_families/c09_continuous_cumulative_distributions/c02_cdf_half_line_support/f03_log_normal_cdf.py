"""This formula is the log-normal CDF minus its value at the root, ``F(u) - F(r)``, with ``F = Phi(log(u)/sigma)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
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
    log_normal_cdf,
    log_normal_cdf_complement,
    log_normal_cdf_difference,
    log_normal_log_normalized_density,
)

from .helpers import (
    HARDER_FURTHER_OUT_REMARK,
    HARDER_WHEN_WIDER_OR_STEEPER_REMARK,
    HalfLineRecipeSpec,
    half_line_recipes,
)


class LogNormalCDFParamConditions(ParamConditionsEnum):
    """`LogNormalCDFParamConditions` holds the conditions on the parameters of `LogNormalCDF`."""

    SIGMA_IS_POSITIVE = r"$\param{sigma} > 0$"


class LogNormalCDF(Formula):
    """`LogNormalCDF` is ``F(u) - F(r)``, with ``F(u) = Phi(log(u)/sigma)``, the log-normal CDF with median 1.

    ``Phi`` is the standard normal CDF and ``sigma`` the standard deviation of ``log(u)``. ``F(u) - F(r)`` is a
    difference of ``Phi``, which `normal_cdf_difference` computes with full precision next to the root. The docstring of
    the category "Continuous cumulative distributions" describes the form and the other parameters.
    """

    number = (2, 9, 2, 3)
    name = "Log-normal CDF"
    stable_id = "bxem09gc"
    param_names = ("sigma", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (LogNormalCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, sigma: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `log_normal_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return log_normal_cdf_difference(u, offset, r, sigma)
        elif u <= 0.0:
            return -log_normal_cdf(r, sigma)
        else:
            return log_normal_cdf_complement(r, sigma)

    def interval_bounds(self, sigma: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of the module `helpers`; the step recipe's small ``sigma`` needs a fine ``r`` step."""
        sigma_axis = ParamAxis("sigma", -1.0, 0.5, 0.05, ParamNotation.POW10)
        return half_line_recipes(
            body=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("sigma", -0.5, 0.5, 0.1, ParamNotation.POW10),),
                log10_range_of_r=(-1.0, 1.0),
                n_tuples=30,
            ),
            lower_tail=HalfLineRecipeSpec(
                shape_axes=(sigma_axis,),
                log10_range_of_r=(-5.0, -0.1),
                n_tuples=100,
                remark=HARDER_FURTHER_OUT_REMARK,
            ),
            upper_tail=HalfLineRecipeSpec(shape_axes=(sigma_axis,), log10_range_of_r=(0.1, 6.0), n_tuples=100),
            step=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("sigma", -2.0, -0.5, 0.05, ParamNotation.POW10),),
                log10_range_of_r=(-0.2, 0.2),
                n_tuples=120,
                log10_step_of_r=0.005,
                remark=HARDER_WHEN_WIDER_OR_STEEPER_REMARK,
            ),
        )

    def check_param_tuple_validity(self, sigma: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogNormalCDFParamConditions
        if not sigma > 0.0:
            return ParamTupleValidity.new_invalid(conditions.SIGMA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (sigma, r, d1, d2),
                interval=self.interval_bounds(sigma, r, d1, d2),
                is_cdf=True,
                log_density_at_root=log_normal_log_normalized_density(r, sigma),
                support=(0.0, math.inf),
            )

    test_cases = (
        FormulaTestCase.value(params={"sigma": 0.5, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),
        # F(e) - F(1) = Phi(1) - 1/2 = erf(1/sqrt(2))/2 at sigma = 1, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"sigma": 1.0, "r": 1.0, "d1": 0.5, "d2": 2.0},
            x=math.e - 1.0,
            c=-1.0,
            expected=0.5 * math.erf(math.sqrt(0.5)),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"sigma": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # sigma <= 0
        FormulaTestCase.invalid(params={"sigma": 1.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),  # the lower bound below 0
        FormulaTestCase.invalid(
            params={"sigma": 0.1, "r": 100.0, "d1": 0.1, "d2": 0.1}
        ),  # the density at the root below 2^-1000
        FormulaTestCase.invalid(params={"sigma": 0.5, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"sigma": 0.5, "r": 1.5, "d1": 1e-20, "d2": 1.0}),
        # f is about 4*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"sigma": 0.1, "r": 41.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"sigma": 1.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogNormalCDFPresentation(FormulaPresentation, formula=LogNormalCDF):
    """This class declares what a reader sees of `LogNormalCDF`."""

    param_presentations = (
        ParamPresentation(
            "sigma",
            latex_symbol=r"\sigma",
            meaning=(
                r"The standard deviation of $\ln(\x)$: a narrow rise around the median 1 when small, a rise over "
                r"several decades of $\x$ when large."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{F}(\x)", r"\normalcdf{\frac{\ln(\x)}{\param{sigma}}}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The log-normal CDF, the normal CDF of $\ln(\x)$, which is flat to all orders at the support's end, shifted "
        "down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the log-normal distribution with median 1.",
        ROOT_MOVES_BY_C_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        r"The expression is the difference of the standard normal CDF between $\ln(\param{r}) / \param{sigma}$ and "
        r"$\ln(\param{r} + \Delta) / \param{sigma}$. Like the normal CDF's formula, this formula computes the "
        r"difference from the distance $\ln(1 + \Delta / \param{r}) / \param{sigma}$ between the 2 arguments, which "
        r"keeps full precision next to the root.",
        CDF_SUPPORT_END_NOTE,
    )
    effect_of_c = ShiftsOrStretchesX()
