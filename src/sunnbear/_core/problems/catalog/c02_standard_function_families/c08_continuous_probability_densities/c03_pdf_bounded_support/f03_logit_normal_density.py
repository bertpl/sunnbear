"""This formula is the logit-normal density minus its value at the root, ``p(u) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    DensityParamConditions,
    DensitySupportEndParamConditions,
    check_distribution_param_tuple_validity,
    density_difference,
    density_difference_off_support,
    interval_in_two_ended_support,
    interval_in_two_ended_support_latex,
    log_density_ratio_note,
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
from sunnbear._core.utils.math_functions import logit_normal_log_density, logit_normal_log_density_ratio

from .helpers import EASIER_WHEN_INTERVAL_STARTS_INSIDE_SUPPORT_REMARK, two_ended_recipe


class LogitNormalDensityParamConditions(ParamConditionsEnum):
    """`LogitNormalDensityParamConditions` holds the conditions on the parameters of `LogitNormalDensity`."""

    SIGMA_IS_POSITIVE = r"$\param{sigma} > 0$"


class LogitNormalDensity(Formula):
    """`LogitNormalDensity` is ``p(u) - p(r)``, with ``p`` the logit-normal density on ``[0, 1]``.

    ``p(u) = exp(-(logit(u) - mu)^2/(2*sigma^2))/(u*(1 - u))``: ``logit(u) = log(u/(1 - u))`` is normally distributed
    with mean ``mu`` and standard deviation ``sigma``. ``p`` is flat to all orders at both ends. The category's
    docstring describes the form and the other parameters.
    """

    number = (2, 8, 3, 3)
    name = "Logit-normal density"
    stable_id = "ex6pyai8"
    param_names = ("mu", "sigma", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (LogitNormalDensityParamConditions, DensityParamConditions, DensitySupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, mu: float, sigma: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` as ``p(r)*expm1(D)``, and at or past an end of the support from ``p = 0``."""
        u, distance_to_upper_end, offset = shifted_or_stretched_position_and_offsets(x, c, r, 1.0)
        log_density_at_root = logit_normal_log_density(r, 1.0 - r, mu, sigma)
        if 0.0 < u < math.inf and distance_to_upper_end > 0.0:
            return density_difference(
                log_density_at_root,
                logit_normal_log_density(u, distance_to_upper_end, mu, sigma),
                logit_normal_log_density_ratio(u, distance_to_upper_end, offset, r, mu, sigma),
            )
        else:
            # p is flat to all orders at both ends, so its limit there is 0; past an end, p is 0 too. u is inf where
            # x - c, or the lower end's position on the x-axis, overflows; u then lies past or at the upper end
            is_at_end = u == 0.0 or distance_to_upper_end == 0.0
            return density_difference_off_support(is_at_end, 0.0, log_density_at_root)

    def interval_bounds(self, mu: float, sigma: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*(1 - r)]``."""
        return interval_in_two_ended_support(r, d1, d2, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes: the lower bound on the support's lower end, and inside the support."""
        shape_axes = (ParamAxis("mu", -3.0, 3.0, 0.05), ParamAxis("sigma", -4.0, 2.0, 0.05, ParamNotation.POW2))
        r_axis = ParamAxis("r", -5.0, -0.3, 0.05, ParamNotation.POW10)
        return (
            two_ended_recipe(
                shape_axes=shape_axes,
                r_axis=r_axis,
                is_bound_at_lower_end=True,
                n_tuples=300,
                remark=(
                    "The lower the density is at the root compared to its highest value, the harder the test problems."
                ),
            ),
            two_ended_recipe(
                shape_axes=shape_axes,
                r_axis=r_axis,
                is_bound_at_lower_end=False,
                n_tuples=200,
                remark=EASIER_WHEN_INTERVAL_STARTS_INSIDE_SUPPORT_REMARK,
            ),
        )

    def check_param_tuple_validity(self, mu: float, sigma: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogitNormalDensityParamConditions
        if not sigma > 0.0:
            return ParamTupleValidity.new_invalid(conditions.SIGMA_IS_POSITIVE)
        elif not 0.0 < r < 1.0:
            return ParamTupleValidity.new_invalid(DensitySupportEndParamConditions.INTERVAL_LIES_INSIDE_SUPPORT)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (mu, sigma, r, d1, d2),
                interval=self.interval_bounds(mu, sigma, r, d1, d2),
                log_density_at_root=logit_normal_log_density(r, 1.0 - r, mu, sigma),
                support=(0.0, 1.0),
            )

    test_cases = (
        # the root, at c = 0.1
        FormulaTestCase.value(
            params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=0.6, c=0.1, expected=0.0
        ),
        # p(0.4) - p(0.5) = e^(-(ln(2/3) - 1/2)^2/2)/0.24 - 4*e^(-1/8), at c = 0.25, where
        # u = x*r/(r + c) = 0.6*0.5/0.75
        FormulaTestCase.value(
            params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 0.5, "d2": 0.5},
            x=0.6,
            c=0.25,
            expected=math.exp(-0.5 * (math.log(2.0 / 3.0) - 0.5) ** 2) / 0.24 - 4.0 * math.exp(-0.125),
            rtol=1e-13,
        ),
        # p(0.6) - p(0.5) = e^(-(ln(3/2) - 1/2)^2/2)/0.24 - 4*e^(-1/8), at c = -0.25, where
        # u = 1 - (1 - x)*(1 - r)/(1 - r - c) = 1 - (1 - x)*0.5/0.75, at x = 0.4
        FormulaTestCase.value(
            params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 0.5, "d2": 0.5},
            x=0.4,
            c=-0.25,
            expected=math.exp(-0.5 * (math.log(1.5) - 0.5) ** 2) / 0.24 - 4.0 * math.exp(-0.125),
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"mu": 0.5, "sigma": -1.0, "r": 0.5, "d1": 0.5, "d2": 0.5}),  # sigma <= 0
        FormulaTestCase.invalid(
            params={"mu": 0.0, "sigma": 1.0, "r": 0.3, "d1": 0.5, "d2": 0.9}
        ),  # the 2nd root, at 0.7, inside
        FormulaTestCase.invalid(
            params={"mu": 3.0, "sigma": 0.0625, "r": 1e-4, "d1": 0.5, "d2": 0.5}
        ),  # the level, below 2^-1000
        FormulaTestCase.invalid(params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        FormulaTestCase.invalid(params={"mu": 0.5, "sigma": 1.0, "r": 1.5, "d1": 0.5, "d2": 0.5}),  # r >= 1
        # the lower bound lies outside the support
        FormulaTestCase.invalid(params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 2.0, "d2": 0.5}),
        # f is about -6*10^-304 at the lower bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"mu": 30.0, "sigma": 1.0, "r": 0.001, "d1": 1e-12, "d2": 1e-12}),
        FormulaTestCase.interval_bounds(
            params={"mu": 0.0, "sigma": 1.0, "r": 0.4, "d1": 1.0, "d2": 1.0}, expected=(0.0, 1.0)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogitNormalDensityPresentation(FormulaPresentation, formula=LogitNormalDensity):
    """This class declares what a reader sees of `LogitNormalDensity`."""

    param_presentations = (
        ParamPresentation(
            "mu",
            latex_symbol=r"\mu",
            meaning=r"The mean of $\ln(\x / (1 - \x))$: it moves the bulk of the density toward an end of the support.",
        ),
        ParamPresentation(
            "sigma",
            latex_symbol=r"\sigma",
            meaning=(
                r"The standard deviation of $\ln(\x / (1 - \x))$: 1 bell when small, 2 peaks next to the ends of the "
                r"support when large."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\frac{1}{\x (1 - \x)} e^{-(\ln(\x / (1 - \x)) - \param{mu})^2 / (2 \param{sigma}^2)}"),
        (r"\tmp{u}", position_in_two_ended_domain_latex("1")),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = interval_in_two_ended_support_latex("1")
    summary = (
        r"The logit-normal density on $[0, 1]$, a bell or 2 peaks next to the ends, flat to all orders at both "
        r"ends, shifted down by its value at the root."
    )
    notes = (
        r"$\fn{p}$ is the density of the logit-normal distribution without its normalizing constant $1 / "
        r"(\param{sigma} \sqrt{2 \pi})$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"-\frac{(v_1 - v_2) (v_1 - v_2 + 2 w)}{2 \param{sigma}^2} - v_1 - v_2",
            symbol_definitions=(
                (r"v_1", r"\ln\left(1 + \frac{\Delta}{\param{r}}\right)"),
                (r"v_2", r"\ln\left(1 - \frac{\Delta}{1 - \param{r}}\right)"),
                (r"w", r"\ln\left(\frac{\param{r}}{1 - \param{r}}\right) - \param{mu}"),
            ),
        ),
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"$v_1 - v_2$ is the change of $\ln(\x / (1 - \x))$ from $\param{r}$ to $\tmp{u}$, so the 1st term of $D$ is "
        r"the change of the exponent of $\fn{p}$: the difference of its 2 squares, written as a product that keeps "
        r"full precision next to the root, where $v_1$ and $v_2$ are small.",
        r"Both ends of the support are flat to all orders: $\fn{p}$ and each of its derivatives tend to 0 there.",
        r"Next to an end, $f$ can round to exactly its constant level $-\fn{p}(\param{r})$ over part of the interval, "
        r"which makes some of the test problems harder.",
    )
    effect_of_c = ShiftsOrStretchesX()
