"""This formula is the logit-normal CDF minus its value at the root, ``F(u) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_SUPPORT_END_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    CDFParamConditions,
    CDFSupportEndParamConditions,
    check_distribution_param_tuple_validity,
    interval_in_two_ended_support,
    interval_in_two_ended_support_latex,
)
from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    position_in_two_ended_domain_latex,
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
from sunnbear._core.utils.math_functions import logit_normal_cdf_difference, logit_normal_log_normalized_density

from .helpers import TwoEndedRecipeKind


class LogitNormalCDFParamConditions(ParamConditionsEnum):
    """`LogitNormalCDFParamConditions` holds the conditions on the parameters of `LogitNormalCDF`."""

    SIGMA_IS_POSITIVE = r"$\param{sigma} > 0$"
    R_IS_BETWEEN_0_AND_1 = r"$0 < \param{r} < 1$"


class LogitNormalCDF(Formula):
    """`LogitNormalCDF` is ``F(u) - F(r)``, with ``F`` the CDF of the logit-normal distribution on ``[0, 1]``.

    ``F(u) = Phi((logit(u) - mu)/sigma)``, with ``Phi`` the standard normal CDF and ``logit(u) = log(u/(1 - u))``.
    The category's docstring describes the form and the other parameters.
    """

    number = (2, 9, 3, 3)
    name = "Logit-normal CDF"
    stable_id = "t6uhm5xq"
    param_names = ("mu", "sigma", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (LogitNormalCDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, mu: float, sigma: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `logit_normal_cdf_difference`, ``u`` the position of ``x`` on the support."""
        u, distance_to_upper_end, offset = shifted_or_stretched_position_and_offsets(x, c, r, 1.0)
        return logit_normal_cdf_difference(u, distance_to_upper_end, offset, r, mu, sigma)

    def interval_bounds(self, mu: float, sigma: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*(1 - r)]``."""
        return interval_in_two_ended_support(r, d1, d2, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the body, tail and step recipes.

        The step recipe's ``mu`` is at most 0, so that the median, ``1/(1 + e^-mu)``, lies in the lower half of the
        support, as the root does.
        """
        return (
            TwoEndedRecipeKind.BODY.recipe(
                shape_axes=(ParamAxis("mu", -1.0, 1.0, 0.1), ParamAxis("sigma", -2.0, 1.0, 0.25, ParamNotation.POW2)),
                r_axis=ParamAxis("r", -1.3, -0.3, 0.05, ParamNotation.POW10),
                n_tuples=75,
            ),
            TwoEndedRecipeKind.TAIL.recipe(
                shape_axes=(ParamAxis("mu", -3.0, 3.0, 0.1), ParamAxis("sigma", -3.0, 2.0, 0.25, ParamNotation.POW2)),
                r_axis=ParamAxis("r", -5.0, -1.35, 0.05, ParamNotation.POW10),
                n_tuples=150,
            ),
            TwoEndedRecipeKind.STEP.recipe(
                shape_axes=(ParamAxis("mu", -1.0, 0.0, 0.1), ParamAxis("sigma", -9.0, -2.25, 0.25, ParamNotation.POW2)),
                r_axis=ParamAxis("r", -0.6, -0.3, 0.05, ParamNotation.POW10),
                n_tuples=150,
            ),
        )

    def check_param_tuple_validity(self, mu: float, sigma: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogitNormalCDFParamConditions
        if not sigma > 0.0:
            return ParamTupleValidity.new_invalid(conditions.SIGMA_IS_POSITIVE)
        elif not 0.0 < r < 1.0:
            return ParamTupleValidity.new_invalid(conditions.R_IS_BETWEEN_0_AND_1)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (mu, sigma, r, d1, d2),
                interval=self.interval_bounds(mu, sigma, r, d1, d2),
                is_cdf=True,
                log_density_at_root=logit_normal_log_normalized_density(r, 1.0 - r, mu, sigma),
                support=(0.0, 1.0),
            )

    test_cases = (
        # the root, at c = 0.1
        FormulaTestCase.value(
            params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=0.6, c=0.1, expected=0.0
        ),
        # F(0.5) - F(0.25) = Phi(0) - Phi(-ln(3)) at mu = 0 and sigma = 1, at c = 0.25, where
        # u = x*r/(r + c) = 1*0.25/0.5
        FormulaTestCase.value(
            params={"mu": 0.0, "sigma": 1.0, "r": 0.25, "d1": 0.5, "d2": 0.5},
            x=1.0,
            c=0.25,
            expected=0.5 - 0.5 * math.erfc(math.log(3.0) * math.sqrt(0.5)),
            rtol=1e-14,
        ),
        # past the support's ends: -F(0.25) and 1 - F(0.25) = Phi(ln(3)), with F(0.25) = Phi(-ln(3))
        FormulaTestCase.value(
            params={"mu": 0.0, "sigma": 1.0, "r": 0.25, "d1": 0.5, "d2": 0.5},
            x=-0.5,
            c=0.0,
            expected=-0.5 * math.erfc(math.log(3.0) * math.sqrt(0.5)),
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"mu": 0.0, "sigma": 1.0, "r": 0.25, "d1": 0.5, "d2": 0.5},
            x=1.5,
            c=0.0,
            expected=0.5 * math.erfc(-math.log(3.0) * math.sqrt(0.5)),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"mu": 0.5, "sigma": -1.0, "r": 0.5, "d1": 0.5, "d2": 0.5}),  # sigma <= 0
        FormulaTestCase.invalid(params={"mu": 0.5, "sigma": 1.0, "r": 1.5, "d1": 0.5, "d2": 0.5}),  # r >= 1
        # the density at the root, at z = (ln(1e-4/(1 - 1e-4)) - 3)/0.0625, about -195, below 2^-1000
        FormulaTestCase.invalid(params={"mu": 3.0, "sigma": 0.0625, "r": 1e-4, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 1e-20, "d2": 0.5}),
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 2.0, "d2": 0.5}),
        # f is about 7*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"mu": 30.0, "sigma": 1.0, "r": 0.001, "d1": 0.5, "d2": 1e-09}),
        FormulaTestCase.interval_bounds(
            params={"mu": 0.0, "sigma": 1.0, "r": 0.4, "d1": 1.0, "d2": 1.0}, expected=(0.0, 1.0)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogitNormalCDFPresentation(FormulaPresentation, formula=LogitNormalCDF):
    """This class declares what a reader sees of `LogitNormalCDF`."""

    param_presentations = (
        ParamPresentation(
            "mu",
            latex_symbol=r"\mu",
            meaning=r"The mean of $\ln(\x / (1 - \x))$: it moves the CDF's rise toward an end of the support.",
        ),
        ParamPresentation(
            "sigma",
            latex_symbol=r"\sigma",
            meaning=(
                r"The standard deviation of $\ln(\x / (1 - \x))$: 1 rise when small, 2 steep rises next to the ends "
                r"of the support when large."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    )
    definitions = (
        (r"\fn{F}(\x)", r"\normalcdf{\frac{\ln(\x / (1 - \x)) - \param{mu}}{\param{sigma}}}"),
        (r"\tmp{u}", position_in_two_ended_domain_latex("1")),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = interval_in_two_ended_support_latex("1")
    summary = (
        "The logit-normal CDF on $[0, 1]$, which is flat to all orders at both ends, shifted down by its value at "
        "the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the logit-normal distribution: the normal CDF of $\ln(\x / (1 - \x))$, with mean "
        r"$\param{mu}$ and standard deviation $\param{sigma}$.",
        ROOT_MOVES_BY_C_NOTE,
        r"The code computes $f$ as the difference of 2 values of the normal CDF, at $(\ln(\param{r} / (1 - \param{r})) "
        r"- \param{mu}) / \param{sigma}$ and at the same expression in $\tmp{u}$.",
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        r"Next to the root, the code computes the difference of the 2 values of the normal CDF as the integral of the "
        r"normal density, and the change of $\ln(\x / (1 - \x))$ from $\param{r}$ to $\tmp{u}$ as $\ln(1 + \Delta / "
        r"\param{r}) - \ln(1 - \Delta / (1 - \param{r}))$, so that $f$ keeps full precision.",
        CDF_SUPPORT_END_NOTE,
        r"The root lies in the lower half of the support: replacing $\param{mu}$ by $-\param{mu}$ gives the mirror "
        r"images in the upper half.",
    )
    effect_of_c = ShiftsOrStretchesX()
