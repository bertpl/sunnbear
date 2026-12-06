"""This formula is the log-logistic density minus its value at the root, ``p(y) - p(r)``."""

import math

import numba

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    DOMAIN_AWARE_LOG_RATIO_NOTE,
    DOMAIN_AWARE_NOTE,
    DOMAIN_AWARE_OFFSET_NOTE,
    INTERVAL_AROUND_ROOT_LATEX,
    ROOT_AND_DISTANCE_PARAMS,
    SUPPORT_END_NOTE,
    SUPPORT_END_PARAM_CONDITIONS,
    density_difference,
    density_difference_off_support,
    domain_aware_position_and_offsets,
    interval_around_root,
    is_density_param_tuple_valid,
    log_position_ratio,
    power_limit_at_end,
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
from sunnbear._core.utils.math_functions import softplus, softplus_difference

from .helpers import HALF_LINE_POSITION_LATEX, half_line_recipes


class LogLogisticDensity(Formula):
    """`LogLogisticDensity` is ``p(y) - p(r)``, with ``p(y) = y^(beta - 1)/(1 + y^beta)^2``, the log-logistic density.

    ``beta`` is the shape: ``p`` behaves as ``y^(beta - 1)`` next to the support's end, a pole for ``beta < 1``, and
    as ``y^(-beta - 1)`` in its tail. The category's docstring describes the form and the other parameters.

    With ``y`` and ``u = y - r`` from `domain_aware_position_and_offsets`, and ``v = log(y/r)``, the formula computes
    ``p(r)*expm1(D)``, with ``D = (beta - 1)*v - 2*(softplus(beta*log(r) + beta*v) - softplus(beta*log(r)))``, since
    ``log(1 + y^beta)`` is softplus of ``beta*log(y)``. `softplus_difference` gives the difference of the 2 values of
    softplus with full precision next to the root.
    """

    number = (2, 10, 2, 8)
    name = "Log-logistic density"
    params = (
        FormulaParam(
            "beta",
            latex_symbol=r"\beta",
            meaning=(
                r"The shape: next to the support's end $\fn{p}$ behaves as $\x^{\param{beta} - 1}$, a pole for "
                r"$\param{beta} < 1$, and in its tail as $\x^{-\param{beta} - 1}$; the median lies at 1."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAMS,
    )
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"\frac{\x^{\param{beta} - 1}}{\left(1 + \x^{\param{beta}}\right)^2}"),
            (r"\tmp{y}", HALF_LINE_POSITION_LATEX),
            (r"\tmp{u}", r"\tmp{y} - \param{r}"),
            (r"\tmp{v}", r"\ln\left(1 + \frac{\tmp{u}}{\param{r}}\right)"),
            (
                r"\tmp{D}",
                r"(\param{beta} - 1) \tmp{v} - 2 \ln\left(1 + \frac{\param{r}^{\param{beta}}}{1 + "
                r"\param{r}^{\param{beta}}} \left(e^{\param{beta} \tmp{v}} - 1\right)\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The log-logistic density, a pole, a falling curve or a skewed bell by its shape, with a power tail, "
            r"shifted down by its value at the root."
        ),
        notes=(
            r"$\fn{p}$ is the density of the log-logistic distribution with scale 1, without its normalizing constant "
            r"$\param{beta}$.",
            DOMAIN_AWARE_LOG_RATIO_NOTE,
            DOMAIN_AWARE_NOTE,
            DOMAIN_AWARE_OFFSET_NOTE,
            SUPPORT_END_NOTE,
            r"The 2nd term of $\tmp{D}$ is $-2 \ln\left((1 + \tmp{y}^{\param{beta}}) / (1 + "
            r"\param{r}^{\param{beta}})\right)$, written in a form that keeps full precision next to the root. Where "
            r"$\param{beta} \tmp{v} > 1$, the 2 logarithms of $1 + \tmp{y}^{\param{beta}}$ and "
            r"$1 + \param{r}^{\param{beta}}$ are subtracted; this far from the root, the subtraction loses at most "
            r"about 8 bits.",
            r"At $\param{beta} = 1$, $\fn{p}(\x)$ is $1 / (1 + \x)^2$.",
        ),
        param_conditions=(r"$\param{beta} > 0$", *DENSITY_PARAM_CONDITIONS, *SUPPORT_END_PARAM_CONDITIONS),
    )
    effect_of_c = EffectOfC.SHIFTS_X_DOMAIN_AWARE

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(y) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        y, _, u = domain_aware_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = _log_density(r, beta)
        if 0.0 < y < math.inf:
            log_y_over_r = log_position_ratio(y, u, r)
            if beta * log_y_over_r <= 1.0:
                softplus_change = softplus_difference(beta * math.log(r), beta * log_y_over_r)
            else:
                # expm1(beta*log_y_over_r) in softplus_difference can overflow here; this far from the root, the plain
                # subtraction loses at most about 8 bits within the recipes' ranges of beta and r
                softplus_change = softplus(beta * math.log(y)) - softplus(beta * math.log(r))
            log_ratio = (beta - 1.0) * log_y_over_r - 2.0 * softplus_change
            return density_difference(log_density_at_root, _log_density(y, beta), log_ratio)
        else:
            # p tends to 0 at y = inf, which y reaches when x - c overflows
            return density_difference_off_support(y == 0.0, power_limit_at_end(beta - 1.0), log_density_at_root)

    def interval_bounds(self, beta: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes, with the bound at the support's end and inside the support."""
        return half_line_recipes(
            shape_axes_at_end=(ParamAxis("beta", 0.0, 5.0, 0.05, ParamNotation.POW2),),
            shape_axes_inside=(ParamAxis("beta", -1.0, 5.0, 0.05, ParamNotation.POW2),),
            n_tuples_at_end=200,
            n_tuples_inside=200,
            reason_at_end=r"$\param{beta}$ starts at 1, so that the density has no pole on the bound.",
        )

    def is_param_tuple_valid(self, beta: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not beta > 0.0:
            return False
        else:
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (beta, r, d1, d2),
                interval=self.interval_bounds(beta, r, d1, d2),
                log_density_at_root=_log_density(r, beta),
                support=(0.0, math.inf),
                has_pole_at_lower_end=beta < 1.0,
            )

    test_cases = (
        # the root
        FormulaTestCase.value(params={"beta": 2.0, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0),
        # p(2) - p(1) = 2/25 - 1/4, at c = 1, where y = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"beta": 2.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=4.0,
            c=1.0,
            expected=2.0 / 25.0 - 1.0 / 4.0,
            rtol=1e-14,
        ),
        # p(3) - p(1) = 3/100 - 1/4, at c = -1, where y = x - c
        FormulaTestCase.value(
            params={"beta": 2.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=2.0,
            c=-1.0,
            expected=3.0 / 100.0 - 1.0 / 4.0,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"beta": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # beta <= 0
        FormulaTestCase.invalid(params={"beta": 0.5, "r": 1.0, "d1": 1.0, "d2": 1.0}),  # the bound on the pole at 0
        FormulaTestCase.invalid(
            params={"beta": 2.0, "r": 0.25, "d1": 0.5, "d2": 8.0}
        ),  # the 2nd root, near 1.1, inside
        # the level, near 10^-500, below 2^-1000
        FormulaTestCase.invalid(params={"beta": 4.0, "r": 1e100, "d1": 0.1, "d2": 0.1}),
        FormulaTestCase.interval_bounds(params={"beta": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, beta: float) -> float:
    """Return ``log p(y) = (beta - 1)*log(y) - 2*softplus(beta*log(y))``, for ``y > 0``."""
    log_y = math.log(y)
    return (beta - 1.0) * log_y - 2.0 * softplus(beta * log_y)
