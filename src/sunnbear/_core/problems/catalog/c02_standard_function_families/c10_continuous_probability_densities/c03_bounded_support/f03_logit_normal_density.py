"""This formula is the logit-normal density minus its value at the root, ``p(y) - p(r)``."""

import math

import numba

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    DOMAIN_AWARE_LOG_RATIO_NOTE,
    DOMAIN_AWARE_NOTE,
    DOMAIN_AWARE_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    SUPPORT_END_PARAM_CONDITIONS,
    density_difference,
    density_difference_off_support,
    domain_aware_position_and_offsets,
    is_density_param_tuple_valid,
    log_position_ratio,
)
from sunnbear._core.problems.core import (
    EffectOfC,
    Formula,
    FormulaParam,
    FormulaPresentation,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
)

from .helpers import (
    ROOT_AND_DISTANCE_PARAMS_IN_TWO_ENDED_SUPPORT,
    interval_in_two_ended_support,
    interval_in_two_ended_support_latex,
    position_in_two_ended_support_latex,
    two_ended_recipe,
)


class LogitNormalDensity(Formula):
    """`LogitNormalDensity` is ``p(y) - p(r)``, with ``p`` the logit-normal density on ``[0, 1]``.

    ``p(y) = exp(-(logit(y) - mu)^2/(2*sigma^2))/(y*(1 - y))``: ``logit(y) = log(y/(1 - y))`` is normally distributed
    with mean ``mu`` and standard deviation ``sigma``. ``p`` is flat to all orders at both ends. The category's
    docstring describes the form and the other parameters.

    With ``y``, ``1 - y`` and ``u = y - r`` from `domain_aware_position_and_offsets`, ``v1 = log(y/r)``,
    ``v2 = log((1 - y)/(1 - r))`` and ``w = logit(r) - mu``, the formula computes ``p(r)*expm1(D)``, with
    ``D = -(v1 - v2)*(v1 - v2 + 2*w)/(2*sigma^2) - v1 - v2``: ``v1 - v2`` is ``logit(y) - logit(r)``, and the product
    is ``(logit(y) - mu)^2 - (logit(r) - mu)^2``, written so that it keeps full precision next to the root.
    """

    number = (2, 10, 3, 3)
    name = "Logit-normal density"
    params = (
        FormulaParam(
            "mu",
            latex_symbol=r"\mu",
            meaning=r"The mean of $\ln(\x / (1 - \x))$: it moves the bulk of the density toward an end of the support.",
        ),
        FormulaParam(
            "sigma",
            latex_symbol=r"\sigma",
            meaning=(
                r"The standard deviation of $\ln(\x / (1 - \x))$: 1 bell when small, 2 peaks next to the ends of the "
                r"support when large."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAMS_IN_TWO_ENDED_SUPPORT,
    )
    presentation = FormulaPresentation(
        definitions=(
            (
                r"\fn{p}(\x)",
                r"\frac{1}{\x (1 - \x)} e^{-(\ln(\x / (1 - \x)) - \param{mu})^2 / (2 \param{sigma}^2)}",
            ),
            (r"\tmp{y}", position_in_two_ended_support_latex("1")),
            (r"\tmp{u}", r"\tmp{y} - \param{r}"),
            (r"\tmp{v_1}", r"\ln\left(1 + \frac{\tmp{u}}{\param{r}}\right)"),
            (r"\tmp{v_2}", r"\ln\left(1 - \frac{\tmp{u}}{1 - \param{r}}\right)"),
            (r"\tmp{w}", r"\ln\left(\frac{\param{r}}{1 - \param{r}}\right) - \param{mu}"),
            (
                r"\tmp{D}",
                r"-\frac{(\tmp{v_1} - \tmp{v_2}) (\tmp{v_1} - \tmp{v_2} + 2 \tmp{w})}{2 \param{sigma}^2} - \tmp{v_1} "
                r"- \tmp{v_2}",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=interval_in_two_ended_support_latex("1"),
        summary=(
            r"The logit-normal density on $[0, 1]$, a bell or 2 peaks next to the ends, flat to all orders at both "
            r"ends, shifted down by its value at the root."
        ),
        notes=(
            r"$\fn{p}$ is the density of the logit-normal distribution without its normalizing constant "
            r"$1 / (\param{sigma} \sqrt{2 \pi})$.",
            DOMAIN_AWARE_LOG_RATIO_NOTE,
            DOMAIN_AWARE_NOTE,
            DOMAIN_AWARE_OFFSET_NOTE,
            SUPPORT_END_NOTE,
            r"$\tmp{v_1} - \tmp{v_2}$ is the change of $\ln(\x / (1 - \x))$ from $\param{r}$ to $\tmp{y}$, so the 1st "
            r"term of $\tmp{D}$ is the change of the exponent of $\fn{p}$: the difference of its 2 squares, written "
            r"as a product that keeps full precision next to the root, where $\tmp{v_1}$ and $\tmp{v_2}$ are small.",
            r"Both ends of the support are flat to all orders: $\fn{p}$ and each of its derivatives tend to 0 there.",
            r"Next to an end, $f$ can round to exactly its constant level $-\fn{p}(\param{r})$ over part of the "
            r"interval: the logit-normal density adds that flat stretch to the catalog, and the stretch makes some of "
            r"its test problems harder.",
        ),
        param_conditions=(r"$\param{sigma} > 0$", *DENSITY_PARAM_CONDITIONS, *SUPPORT_END_PARAM_CONDITIONS),
    )
    effect_of_c = EffectOfC.SHIFTS_X_DOMAIN_AWARE

    @staticmethod
    def parametrized_fun(x: float, c: float, mu: float, sigma: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(y) - p(r)`` as ``p(r)*expm1(D)``, and at or past an end of the support from ``p = 0``."""
        y, distance_to_upper_end, u = domain_aware_position_and_offsets(x, c, r, 1.0)
        log_density_at_root = _log_density(r, 1.0 - r, mu, sigma)
        if 0.0 < y < math.inf and distance_to_upper_end > 0.0:
            v1 = log_position_ratio(y, u, r)
            v2 = log_position_ratio(distance_to_upper_end, -u, 1.0 - r)
            w = math.log(r) - math.log1p(-r) - mu
            log_ratio = -(v1 - v2) * (v1 - v2 + 2.0 * w) / (2.0 * sigma * sigma) - v1 - v2
            log_density = _log_density(y, distance_to_upper_end, mu, sigma)
            return density_difference(log_density_at_root, log_density, log_ratio)
        else:
            # p is flat to all orders at both ends, so its limit there is 0; past an end, p is 0 too. y is inf where
            # x - c, or the lower end's position on the x-axis, overflows; y then lies past or at the upper end
            is_at_end = y == 0.0 or distance_to_upper_end == 0.0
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
                n_tuples=200,
                summary_start=r"The lower bound on the support's lower end, $\param{d1} = 1$",
            ),
            two_ended_recipe(
                shape_axes=shape_axes,
                r_axis=r_axis,
                is_bound_at_lower_end=False,
                n_tuples=200,
                summary_start=r"The lower bound inside the support, $\param{d1} < 1$",
            ),
        )

    def is_param_tuple_valid(self, mu: float, sigma: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (sigma > 0.0 and 0.0 < r < 1.0):
            return False
        else:
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (mu, sigma, r, d1, d2),
                interval=self.interval_bounds(mu, sigma, r, d1, d2),
                log_density_at_root=_log_density(r, 1.0 - r, mu, sigma),
                support=(0.0, 1.0),
            )

    test_cases = (
        # the root, at c = 0.1
        FormulaTestCase.value(
            params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=0.6, c=0.1, expected=0.0
        ),
        # p(0.4) - p(0.5) = e^(-(ln(2/3) - 1/2)^2/2)/0.24 - 4*e^(-1/8), at c = 0.25, where
        # y = x*r/(r + c) = 0.6*0.5/0.75
        FormulaTestCase.value(
            params={"mu": 0.5, "sigma": 1.0, "r": 0.5, "d1": 0.5, "d2": 0.5},
            x=0.6,
            c=0.25,
            expected=math.exp(-0.5 * (math.log(2.0 / 3.0) - 0.5) ** 2) / 0.24 - 4.0 * math.exp(-0.125),
            rtol=1e-13,
        ),
        # p(0.6) - p(0.5) = e^(-(ln(3/2) - 1/2)^2/2)/0.24 - 4*e^(-1/8), at c = -0.25, where
        # y = 1 - (1 - x)*(1 - r)/(1 - r - c) = 1 - (1 - x)*0.5/0.75, at x = 0.4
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
        FormulaTestCase.interval_bounds(
            params={"mu": 0.0, "sigma": 1.0, "r": 0.4, "d1": 1.0, "d2": 1.0}, expected=(0.0, 1.0)
        ),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, distance_to_upper_end: float, mu: float, sigma: float) -> float:
    """Return ``log p(y) = -(logit(y) - mu)^2/(2*sigma^2) - log(y) - log(1 - y)``, for ``0 < y < 1``.

    `distance_to_upper_end` is ``1 - y``, which the caller computes with full precision next to the upper end.
    """
    log_y = math.log(y)
    log_distance_to_upper_end = math.log(distance_to_upper_end)
    w = log_y - log_distance_to_upper_end - mu
    return -w * w / (2.0 * sigma * sigma) - log_y - log_distance_to_upper_end
