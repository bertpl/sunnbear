"""This formula is the log-logistic CDF minus its value at the root, ``F(u) - F(r)``, with ``F = 1/(1 + u^-beta)``."""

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
    log_logistic_cdf,
    log_logistic_cdf_complement,
    log_logistic_cdf_difference,
    log_logistic_log_normalized_density,
)

from .helpers import (
    HARDER_WHEN_INTERVAL_EXTENDS_BEYOND_ROOT_REMARK,
    HARDER_WHEN_WIDER_OR_STEEPER_REMARK,
    HalfLineRecipeSpec,
    half_line_recipes,
)


class LogLogisticCDFParamConditions(ParamConditionsEnum):
    """`LogLogisticCDFParamConditions` holds the conditions on the parameters of `LogLogisticCDF`."""

    BETA_IS_POSITIVE = r"$\param{beta} > 0$"


class LogLogisticCDF(Formula):
    """`LogLogisticCDF` is ``F(u) - F(r)``, with ``F(u) = u^beta/(1 + u^beta)``, the log-logistic CDF with median 1.

    ``beta`` is the shape. ``F(u) - F(r)`` is computed by an exact identity, a product whose factors keep their relative
    precision. The docstring of the category "Continuous cumulative distributions" describes the form and the other
    parameters.
    """

    number = (2, 9, 2, 8)
    name = "Log-logistic CDF"
    stable_id = "rfbt6xs2"
    param_names = ("beta", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (LogLogisticCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `log_logistic_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return log_logistic_cdf_difference(u, offset, r, beta)
        elif u <= 0.0:
            return -log_logistic_cdf(r, beta)
        else:
            return log_logistic_cdf_complement(r, beta)

    def interval_bounds(self, beta: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of the module `helpers`; the step recipe's large ``beta`` needs a fine step of ``r``."""
        return half_line_recipes(
            body=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("beta", -1.0, 3.0, 0.25, ParamNotation.POW2),),
                log10_range_of_r=(-1.0, 1.0),
                n_tuples=31,
            ),
            lower_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("beta", 0.0, 4.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(-4.0, -0.1),
                n_tuples=100,
            ),
            upper_tail=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("beta", -1.0, 4.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(0.1, 4.0),
                n_tuples=100,
                remark=(
                    f"{HARDER_WHEN_INTERVAL_EXTENDS_BEYOND_ROOT_REMARK} "
                    "A root still further out hardly changes the difficulty."
                ),
            ),
            step=HalfLineRecipeSpec(
                shape_axes=(ParamAxis("beta", 4.0, 7.0, 0.1, ParamNotation.POW2),),
                log10_range_of_r=(-0.08, 0.08),
                n_tuples=121,
                log10_step_of_r=0.002,
                remark=HARDER_WHEN_WIDER_OR_STEEPER_REMARK,
            ),
        )

    def check_param_tuple_validity(self, beta: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogLogisticCDFParamConditions
        if not beta > 0.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (beta, r, d1, d2),
                interval=self.interval_bounds(beta, r, d1, d2),
                is_cdf=True,
                log_density_at_root=log_logistic_log_normalized_density(r, beta),
                support=(0.0, math.inf),
            )

    test_cases = (
        FormulaTestCase.value(params={"beta": 2.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),
        # F(2) - F(1) = 4/5 - 1/2 at beta = 2, at c = 1, where u = x*r/(r + c) = 4*1/2
        FormulaTestCase.value(
            params={"beta": 2.0, "r": 1.0, "d1": 0.5, "d2": 2.0}, x=4.0, c=1.0, expected=0.3, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"beta": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # beta <= 0
        FormulaTestCase.invalid(params={"beta": 2.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),  # the lower bound below 0
        # the density at the root below 2^-1000
        FormulaTestCase.invalid(params={"beta": 2.0, "r": 1e300, "d1": 0.1, "d2": 0.1}),
        FormulaTestCase.invalid(params={"beta": 2.0, "r": 1.5, "d1": 0.0, "d2": 1.0}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"beta": 2.0, "r": 1.5, "d1": 1e-20, "d2": 1.0}),
        # f is about -8*10^-303 at the lower bound and 10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"beta": 2.0, "r": 1e-151, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"beta": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogLogisticCDFPresentation(FormulaPresentation, formula=LogLogisticCDF):
    """This class declares what a reader sees of `LogLogisticCDF`."""

    param_presentations = (
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=(
                r"The shape: next to the support's end $\fn{F}$ rises as $\x^{\param{beta}}$, and $1 - \fn{F}$ falls "
                r"as $\x^{-\param{beta}}$; the rise around the median 1 narrows as $\param{beta}$ grows."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{F}(\x)", r"\frac{\x^{\param{beta}}}{1 + \x^{\param{beta}}}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The log-logistic CDF, the logistic function of $\param{beta} \ln(\x)$, with power tails at both ends, "
        "shifted down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the log-logistic distribution with scale 1.",
        ROOT_MOVES_BY_C_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        r"With $s(t) = 1 / (1 + e^{-t})$ the logistic function, $a = \param{beta} \ln(\param{r})$ and $d = "
        r"\param{beta} \ln(1 + \Delta / \param{r})$, $f$ is computed as $$(1 - e^{-d}) \, s(a + d) \, s(-a)$$ for $d "
        r"\ge 0$, and $-(1 - e^{d}) \, s(a) \, s(-a - d)$ for $d < 0$: products in which no 2 nearly equal values are "
        r"subtracted.",
        CDF_SUPPORT_END_NOTE,
        r"At $\param{beta} = 1$, $\fn{F}(\x)$ is $\x / (1 + \x)$.",
    )
    effect_of_c = ShiftsOrStretchesX()
