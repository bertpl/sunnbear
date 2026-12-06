"""This formula is the log-normal density minus its value at the root, ``p(y) - p(r)``."""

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

from .helpers import HALF_LINE_POSITION_LATEX, half_line_recipes


class LogNormalDensity(Formula):
    """`LogNormalDensity` is ``p(y) - p(r)``, with ``p(y) = exp(-log(y)^2/(2*sigma^2))/y``, the log-normal density.

    ``sigma`` is the standard deviation of ``log(y)``; the median lies at 1, and ``p`` is flat to all orders at the
    support's end. The category's docstring describes the form and the other parameters.

    With ``y`` and ``u = y - r`` from `domain_aware_position_and_offsets`, and ``v = log(y/r)``, the formula computes
    ``p(r)*expm1(D)``, with ``D = -v*(2*log(r) + v)/(2*sigma^2) - v``: ``v*(2*log(r) + v)`` is
    ``log(y)^2 - log(r)^2``, written so that it keeps full precision next to the root.
    """

    number = (2, 10, 2, 3)
    name = "Log-normal density"
    params = (
        FormulaParam(
            "sigma",
            latex_symbol=r"\sigma",
            meaning=(
                r"The standard deviation of $\ln(\x)$: a narrow bell when small, a skewed one when large; the mode "
                r"lies at $e^{-\param{sigma}^2}$."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAMS,
    )
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"\frac{1}{\x} e^{-\ln(\x)^2 / (2 \param{sigma}^2)}"),
            (r"\tmp{y}", HALF_LINE_POSITION_LATEX),
            (r"\tmp{u}", r"\tmp{y} - \param{r}"),
            (r"\tmp{v}", r"\ln\left(1 + \frac{\tmp{u}}{\param{r}}\right)"),
            (r"\tmp{D}", r"-\frac{\tmp{v} (2 \ln(\param{r}) + \tmp{v})}{2 \param{sigma}^2} - \tmp{v}"),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=r"The log-normal density, a bell with a long right tail, shifted down by its value at the root.",
        notes=(
            r"$\fn{p}$ is the density of the log-normal distribution with median 1 without its normalizing constant "
            r"$1 / (\param{sigma} \sqrt{2 \pi})$.",
            DOMAIN_AWARE_LOG_RATIO_NOTE,
            DOMAIN_AWARE_NOTE,
            DOMAIN_AWARE_OFFSET_NOTE,
            SUPPORT_END_NOTE,
            r"$\tmp{D}$ equals $-(\ln(\tmp{y})^2 - \ln(\param{r})^2) / (2 \param{sigma}^2) - \tmp{v}$; the difference "
            r"of the 2 squares is written as $\tmp{v} (2 \ln(\param{r}) + \tmp{v})$, which keeps full precision next "
            r"to the root, where $\tmp{v}$ is small.",
            r"The support's end is flat to all orders: $\fn{p}$ and each of its derivatives tend to 0 there.",
        ),
        param_conditions=(r"$\param{sigma} > 0$", *DENSITY_PARAM_CONDITIONS, *SUPPORT_END_PARAM_CONDITIONS),
    )
    effect_of_c = EffectOfC.SHIFTS_X_DOMAIN_AWARE

    @staticmethod
    def parametrized_fun(x: float, c: float, sigma: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(y) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        y, _, u = domain_aware_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = _log_density(r, sigma)
        if 0.0 < y < math.inf:
            log_y_over_r = log_position_ratio(y, u, r)
            log_ratio = -log_y_over_r * (2.0 * math.log(r) + log_y_over_r) / (2.0 * sigma * sigma) - log_y_over_r
            return density_difference(log_density_at_root, _log_density(y, sigma), log_ratio)
        else:
            # p is flat to all orders at the support's end, so its limit there is 0; p also tends to 0 at y = inf,
            # which y reaches when x - c overflows
            return density_difference_off_support(y == 0.0, 0.0, log_density_at_root)

    def interval_bounds(self, sigma: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes, with the bound at the support's end and inside the support."""
        return half_line_recipes(
            shape_axes_at_end=(ParamAxis("sigma", -1.5, 0.5, 0.02, ParamNotation.POW10),),
            shape_axes_inside=(ParamAxis("sigma", -1.5, 0.5, 0.02, ParamNotation.POW10),),
            n_tuples_at_end=300,
            n_tuples_inside=200,
        )

    def is_param_tuple_valid(self, sigma: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not sigma > 0.0:
            return False
        else:
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (sigma, r, d1, d2),
                interval=self.interval_bounds(sigma, r, d1, d2),
                log_density_at_root=_log_density(r, sigma),
                support=(0.0, math.inf),
            )

    test_cases = (
        # the root
        FormulaTestCase.value(params={"sigma": 1.0, "r": 2.0, "d1": 0.5, "d2": 1.0}, x=2.5, c=0.5, expected=0.0),
        # p(2) - p(1) = e^(-ln(2)^2/2)/2 - 1, at c = 1, where y = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"sigma": 1.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=4.0,
            c=1.0,
            expected=math.exp(-0.5 * math.log(2.0) ** 2) / 2.0 - 1.0,
            rtol=1e-14,
        ),
        # p(3) - p(1) = e^(-ln(3)^2/2)/3 - 1, at c = -1, where y = x - c
        FormulaTestCase.value(
            params={"sigma": 1.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=2.0,
            c=-1.0,
            expected=math.exp(-0.5 * math.log(3.0) ** 2) / 3.0 - 1.0,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"sigma": -1.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # sigma <= 0
        FormulaTestCase.invalid(
            params={"sigma": 1.0, "r": 0.2, "d1": 0.5, "d2": 4.0}
        ),  # the 2nd root, near 0.68, inside
        FormulaTestCase.invalid(params={"sigma": 0.1, "r": 100.0, "d1": 0.1, "d2": 0.1}),  # the level, below 2^-1000
        FormulaTestCase.interval_bounds(params={"sigma": 1.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, sigma: float) -> float:
    """Return ``log p(y) = -log(y)^2/(2*sigma^2) - log(y)``."""
    log_y = math.log(y)
    return -log_y * log_y / (2.0 * sigma * sigma) - log_y
