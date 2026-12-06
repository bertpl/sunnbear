"""This formula is the beta density minus its value at the root, ``p(y) - p(r)``."""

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

from .helpers import (
    ROOT_AND_DISTANCE_PARAMS_IN_TWO_ENDED_SUPPORT,
    interval_in_two_ended_support,
    interval_in_two_ended_support_latex,
    position_in_two_ended_support_latex,
    two_ended_recipe,
)


class BetaDensity(Formula):
    """`BetaDensity` is ``p(y) - p(r)``, with ``p(y) = y^(alpha - 1)*(1 - y)^(beta - 1)``, the beta density.

    The support is ``[0, 1]``. ``alpha`` and ``beta`` set the behavior at the lower and the upper end: a pole where the
    parameter is below 1, a zero where it is above 1. The category's docstring describes the form and the other
    parameters.

    With ``y``, ``1 - y`` and ``u = y - r`` from `domain_aware_position_and_offsets`, the formula computes
    ``p(r)*expm1(D)``, with ``D = (alpha - 1)*log(y/r) + (beta - 1)*log((1 - y)/(1 - r))``.
    """

    number = (2, 10, 3, 1)
    name = "Beta density"
    params = (
        FormulaParam(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=r"The exponent at the support's lower end: a pole there for $\param{alpha} < 1$, a zero above 1.",
        ),
        FormulaParam(
            "beta",
            latex_symbol=r"\beta",
            meaning=r"The exponent at the support's upper end: a pole there for $\param{beta} < 1$, a zero above 1.",
        ),
        *ROOT_AND_DISTANCE_PARAMS_IN_TWO_ENDED_SUPPORT,
    )
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"\x^{\param{alpha} - 1} (1 - \x)^{\param{beta} - 1}"),
            (r"\tmp{y}", position_in_two_ended_support_latex("1")),
            (r"\tmp{u}", r"\tmp{y} - \param{r}"),
            (
                r"\tmp{D}",
                r"(\param{alpha} - 1) \ln\left(1 + \frac{\tmp{u}}{\param{r}}\right) + (\param{beta} - 1) "
                r"\ln\left(1 - \frac{\tmp{u}}{1 - \param{r}}\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=interval_in_two_ended_support_latex("1"),
        summary=(
            r"The beta density on $[0, 1]$, with a pole, a finite value or a zero at each end, shifted down by its "
            r"value at the root."
        ),
        notes=(
            r"$\fn{p}$ is the density of the beta distribution without its normalizing constant "
            r"$1 / \mathrm{B}(\param{alpha}, \param{beta})$.",
            DOMAIN_AWARE_LOG_RATIO_NOTE,
            DOMAIN_AWARE_NOTE,
            DOMAIN_AWARE_OFFSET_NOTE,
            SUPPORT_END_NOTE,
            r"$\param{d2} = 1$, the last value of its axis, puts the upper bound on the support's upper end; a tuple "
            r"with a pole there is invalid.",
            r"The root lies in the lower half of the support: swapping $\param{alpha}$ and $\param{beta}$ gives the "
            r"mirror images in the upper half.",
            r"The named cases below have a recipe of their own, because the logarithmic axes of the exponents miss "
            r"them and they add test problems of the lowest difficulty.",
            r"The arcsine density, at $\param{alpha} = \param{beta} = 1/2$, has a pole at each end.",
            r"The Wigner semicircle, at $\param{alpha} = \param{beta} = 3/2$, has an infinite slope at each end.",
            r"The PERT density with its mode at 1/4 lies at $\param{alpha} = 2$ and $\param{beta} = 4$; the symmetric "
            r"PERT density, at $\param{alpha} = \param{beta} = 3$, is not a named case.",
        ),
        param_conditions=(
            r"$\param{alpha} > 0$ and $\param{beta} > 0$",
            *DENSITY_PARAM_CONDITIONS,
            *SUPPORT_END_PARAM_CONDITIONS,
        ),
    )
    effect_of_c = EffectOfC.SHIFTS_X_DOMAIN_AWARE

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(y) - p(r)`` as ``p(r)*expm1(D)``, and at or past a support end from the limit of ``p``."""
        y, distance_to_upper_end, u = domain_aware_position_and_offsets(x, c, r, 1.0)
        log_density_at_root = _log_density(r, 1.0 - r, alpha, beta)
        if 0.0 < y < math.inf and distance_to_upper_end > 0.0:
            log_ratio = (alpha - 1.0) * log_position_ratio(y, u, r) + (beta - 1.0) * log_position_ratio(
                distance_to_upper_end, -u, 1.0 - r
            )
            log_density = _log_density(y, distance_to_upper_end, alpha, beta)
            return density_difference(log_density_at_root, log_density, log_ratio)
        elif y == 0.0:
            return density_difference_off_support(True, power_limit_at_end(alpha - 1.0), log_density_at_root)
        elif distance_to_upper_end == 0.0:
            return density_difference_off_support(True, power_limit_at_end(beta - 1.0), log_density_at_root)
        else:
            return density_difference_off_support(False, 0.0, log_density_at_root)

    def interval_bounds(self, alpha: float, beta: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*(1 - r)]``."""
        return interval_in_two_ended_support(r, d1, d2, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 5 recipes: the lower bound on the lower end, inside the support, and 3 named cases inside."""
        r_axis = ParamAxis("r", -4.0, -0.3, 0.05, ParamNotation.POW10)
        shape_axes = (
            ParamAxis("alpha", -0.5, 1.5, 0.05, ParamNotation.POW10),
            ParamAxis("beta", -0.5, 1.5, 0.05, ParamNotation.POW10),
        )
        named_cases = (
            (0.5, 0.5, 100, "The arcsine density"),
            (1.5, 1.5, 100, "The Wigner semicircle"),
            (2.0, 4.0, 100, "The PERT density with its mode at 1/4"),
        )
        return (
            two_ended_recipe(
                shape_axes=(ParamAxis("alpha", 0.0, 1.5, 0.05, ParamNotation.POW10), shape_axes[1]),
                r_axis=r_axis,
                is_bound_at_lower_end=True,
                n_tuples=100,
                summary_start=r"The lower bound on the support's lower end, $\param{d1} = 1$",
                reason=r"$\param{alpha}$ starts at 1, so that the density has no pole on the bound.",
            ),
            two_ended_recipe(
                shape_axes=shape_axes,
                r_axis=r_axis,
                is_bound_at_lower_end=False,
                n_tuples=200,
                summary_start=r"The lower bound inside the support, $\param{d1} < 1$",
            ),
            *(
                two_ended_recipe(
                    shape_axes=(ParamAxis("alpha", alpha, alpha, 1.0), ParamAxis("beta", beta, beta, 1.0)),
                    r_axis=r_axis,
                    is_bound_at_lower_end=False,
                    n_tuples=n_tuples,
                    summary_start=rf"{name}, $\param{{alpha}} = {alpha:g}$ and $\param{{beta}} = {beta:g}$",
                )
                for alpha, beta, n_tuples, name in named_cases
            ),
        )

    def is_param_tuple_valid(self, alpha: float, beta: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (alpha > 0.0 and beta > 0.0):
            return False
        else:
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (alpha, beta, r, d1, d2),
                interval=self.interval_bounds(alpha, beta, r, d1, d2),
                log_density_at_root=_log_density(r, 1.0 - r, alpha, beta),
                support=(0.0, 1.0),
                has_pole_at_lower_end=alpha < 1.0,
                has_pole_at_upper_end=beta < 1.0,
            )

    test_cases = (
        # the root, at c = 0.1
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.5, "d1": 0.5, "d2": 0.5}, x=0.6, c=0.1, expected=0.0
        ),
        # p(0.5) - p(0.6), at c = 0.2, where y = x*r/(r + c) = x*0.6/0.8 = 0.5; p(y) = y*(1 - y)^3
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.6, "d1": 0.5, "d2": 0.5},
            x=0.8 * 0.5 / 0.6,
            c=0.2,
            expected=0.5 * 0.5**3 - 0.6 * 0.4**3,
            rtol=1e-13,
        ),
        # p(0.6) - p(0.5), at c = -0.25, where y = 1 - (1 - x)*(1 - r)/(1 - r - c) = 1 - (1 - x)*0.5/0.75, at x = 0.4
        FormulaTestCase.value(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.5, "d1": 0.5, "d2": 0.5},
            x=0.4,
            c=-0.25,
            expected=0.6 * 0.4**3 - 0.5 * 0.5**3,
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"alpha": -1.0, "beta": 2.0, "r": 0.5, "d1": 0.5, "d2": 0.5}),  # alpha <= 0
        FormulaTestCase.invalid(params={"alpha": 0.5, "beta": 2.0, "r": 0.1, "d1": 1.0, "d2": 0.5}),  # pole on a
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 0.5, "r": 0.9, "d1": 0.1, "d2": 1.0}),  # pole on b
        FormulaTestCase.invalid(params={"alpha": 2.0, "beta": 4.0, "r": 0.1, "d1": 0.5, "d2": 0.9}),  # 2nd root inside
        FormulaTestCase.invalid(params={"alpha": 30.0, "beta": 30.0, "r": 1e-12, "d1": 0.5, "d2": 0.01}),  # the level
        FormulaTestCase.interval_bounds(
            params={"alpha": 2.0, "beta": 4.0, "r": 0.4, "d1": 1.0, "d2": 1.0}, expected=(0.0, 1.0)
        ),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, distance_to_upper_end: float, alpha: float, beta: float) -> float:
    """Return ``log p(y) = (alpha - 1)*log(y) + (beta - 1)*log(1 - y)``, for ``0 < y < 1``.

    `distance_to_upper_end` is ``1 - y``, which the caller computes with full precision next to the upper end.
    """
    return (alpha - 1.0) * math.log(y) + (beta - 1.0) * math.log(distance_to_upper_end)
