"""This formula is the F density minus its value at the root, ``p(y) - p(r)``."""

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
    ParamRounding,
)

from .helpers import HALF_LINE_POSITION_LATEX, half_line_recipes


class FDensity(Formula):
    """`FDensity` is ``p(y) - p(r)``, with ``p(y) = y^(nu1/2 - 1)*(1 + nu1*y/nu2)^(-(nu1 + nu2)/2)``, the F density.

    ``nu1`` and ``nu2`` are the degrees of freedom of the numerator and the denominator: next to the support's end,
    ``p`` behaves as ``y^(nu1/2 - 1)``, a pole for ``nu1 < 2``, and its tail falls as ``y^(-nu2/2 - 1)``. The category's
    docstring describes the form and the other parameters.

    With ``y`` and ``u = y - r`` from `domain_aware_position_and_offsets`, the formula computes ``p(r)*expm1(D)``, with
    ``D = (nu1/2 - 1)*log(y/r) - (nu1 + nu2)/2*log1p(nu1*u/(nu2 + nu1*r))``: the argument of ``log1p`` is
    ``(1 + nu1*y/nu2)/(1 + nu1*r/nu2) - 1``, written so that it keeps full precision next to the root.
    """

    number = (2, 10, 2, 5)
    name = "F density"
    params = (
        FormulaParam(
            "nu1",
            latex_symbol=r"\nu_1",
            meaning=(
                r"The numerator's degrees of freedom: next to the support's end $\fn{p}$ behaves as "
                r"$\x^{\param{nu1}/2 - 1}$, a pole for $\param{nu1} < 2$, a finite value at 2 and a zero above."
            ),
        ),
        FormulaParam(
            "nu2",
            latex_symbol=r"\nu_2",
            meaning=r"The denominator's degrees of freedom: the tail falls as $\x^{-\param{nu2}/2 - 1}$.",
        ),
        *ROOT_AND_DISTANCE_PARAMS,
    )
    presentation = FormulaPresentation(
        definitions=(
            (
                r"\fn{p}(\x)",
                r"\x^{\param{nu1}/2 - 1} \left(1 + \frac{\param{nu1} \x}{\param{nu2}}\right)^{-(\param{nu1} + "
                r"\param{nu2})/2}",
            ),
            (r"\tmp{y}", HALF_LINE_POSITION_LATEX),
            (r"\tmp{u}", r"\tmp{y} - \param{r}"),
            (
                r"\tmp{D}",
                r"\left(\frac{\param{nu1}}{2} - 1\right) \ln\left(1 + \frac{\tmp{u}}{\param{r}}\right) - "
                r"\frac{\param{nu1} + \param{nu2}}{2} \ln\left(1 + \frac{\param{nu1} \tmp{u}}{\param{nu2} + "
                r"\param{nu1} \param{r}}\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The F density, a pole, a falling curve or a skewed bell by its degrees of freedom, each with a power "
            r"tail, shifted down by its value at the root."
        ),
        notes=(
            r"$\fn{p}$ is the density of the F distribution without its normalizing constant "
            r"$(\param{nu1} / \param{nu2})^{\param{nu1}/2} / \mathrm{B}(\param{nu1}/2, \param{nu2}/2)$.",
            DOMAIN_AWARE_LOG_RATIO_NOTE,
            DOMAIN_AWARE_NOTE,
            DOMAIN_AWARE_OFFSET_NOTE,
            SUPPORT_END_NOTE,
            r"$\tmp{D}$ equals $(\param{nu1}/2 - 1) \ln(\tmp{y} / \param{r}) - (\param{nu1} + \param{nu2})/2 "
            r"\ln((\param{nu2} + \param{nu1} \tmp{y}) / (\param{nu2} + \param{nu1} \param{r}))$; the 2nd ratio is "
            r"written as $1 + \param{nu1} \tmp{u} / (\param{nu2} + \param{nu1} \param{r})$, which keeps full precision "
            r"next to the root.",
            r"Statistics references often write the degrees of freedom $\param{nu1}$ and $\param{nu2}$ as $d_1$ and "
            r"$d_2$; this formula uses $\param{d1}$ and $\param{d2}$ for the distances from the root to the bounds.",
            r"The beta prime density is this density on a scaled $\x$-axis, with exponents $\param{nu1}/2$ and "
            r"$\param{nu2}/2$; the beta prime density has no formula of its own, since its non-integer exponents add "
            r"no variety that the gamma, Weibull and log-logistic densities lack.",
        ),
        param_conditions=(
            r"$\param{nu1} > 0$ and $\param{nu2} > 0$",
            *DENSITY_PARAM_CONDITIONS,
            *SUPPORT_END_PARAM_CONDITIONS,
        ),
    )
    effect_of_c = EffectOfC.SHIFTS_X_DOMAIN_AWARE

    @staticmethod
    def parametrized_fun(x: float, c: float, nu1: float, nu2: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(y) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        y, _, u = domain_aware_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = _log_density(r, nu1, nu2)
        if 0.0 < y < math.inf:
            log_ratio = (0.5 * nu1 - 1.0) * log_position_ratio(y, u, r) - 0.5 * (nu1 + nu2) * math.log1p(
                nu1 * u / (nu2 + nu1 * r)
            )
            return density_difference(log_density_at_root, _log_density(y, nu1, nu2), log_ratio)
        else:
            # p tends to 0 at y = inf, which y reaches when x - c overflows
            return density_difference_off_support(y == 0.0, power_limit_at_end(0.5 * nu1 - 1.0), log_density_at_root)

    def interval_bounds(self, nu1: float, nu2: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes, with the bound at the support's end and inside the support."""
        nu2_axis = ParamAxis("nu2", 0.0, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER)
        return half_line_recipes(
            shape_axes_at_end=(
                ParamAxis("nu1", 0.3, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                nu2_axis,
            ),
            shape_axes_inside=(
                ParamAxis("nu1", 0.0, 2.0, 0.05, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
                nu2_axis,
            ),
            n_tuples_at_end=200,
            n_tuples_inside=200,
            reason_at_end=r"$\param{nu1}$ starts at 2, so that the density has no pole on the bound.",
        )

    def is_param_tuple_valid(self, nu1: float, nu2: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (nu1 > 0.0 and nu2 > 0.0):
            return False
        else:
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (nu1, nu2, r, d1, d2),
                interval=self.interval_bounds(nu1, nu2, r, d1, d2),
                log_density_at_root=_log_density(r, nu1, nu2),
                support=(0.0, math.inf),
                has_pole_at_lower_end=nu1 < 2.0,
            )

    test_cases = (
        # the root
        FormulaTestCase.value(
            params={"nu1": 4.0, "nu2": 4.0, "r": 0.5, "d1": 0.5, "d2": 1.0}, x=1.0, c=0.5, expected=0.0
        ),
        # p(2) - p(1) = 2/3^4 - 1/2^4, at c = 1, where y = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"nu1": 4.0, "nu2": 4.0, "r": 1.0, "d1": 0.5, "d2": 1.0},
            x=4.0,
            c=1.0,
            expected=2.0 / 81.0 - 1.0 / 16.0,
            rtol=1e-14,
        ),
        # p(3) - p(1) = 3/4^4 - 1/2^4, at c = -1, where y = x - c
        FormulaTestCase.value(
            params={"nu1": 4.0, "nu2": 4.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=2.0,
            c=-1.0,
            expected=3.0 / 256.0 - 1.0 / 16.0,
            rtol=1e-14,
        ),
        # the bound on the pole at 0
        FormulaTestCase.invalid(params={"nu1": -1.0, "nu2": 2.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # nu1 <= 0
        FormulaTestCase.invalid(params={"nu1": 1.0, "nu2": 4.0, "r": 1.0, "d1": 1.0, "d2": 1.0}),
        # the 2nd root, near 0.9, inside
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 4.0, "r": 0.1, "d1": 0.5, "d2": 9.0}),
        # the level, below 2^-1000
        FormulaTestCase.invalid(params={"nu1": 4.0, "nu2": 100.0, "r": 1e10, "d1": 0.1, "d2": 0.1}),
        FormulaTestCase.interval_bounds(
            params={"nu1": 4.0, "nu2": 4.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)
        ),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, nu1: float, nu2: float) -> float:
    """Return ``log p(y) = (nu1/2 - 1)*log(y) - (nu1 + nu2)/2*log1p(nu1*y/nu2)``."""
    return (0.5 * nu1 - 1.0) * math.log(y) - 0.5 * (nu1 + nu2) * math.log1p(nu1 * y / nu2)
