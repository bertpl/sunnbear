"""This formula is the logistic density minus its value at the root, ``p(x - c) - p(r)``."""

import math

import numba

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    LOG_RATIO_NOTE,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAMS,
    density_difference,
    interval_around_root,
    is_density_param_tuple_valid,
    offset_from_root,
)
from sunnbear._core.problems.core import EffectOfC, Formula, FormulaPresentation, FormulaTestCase, ParamRecipe
from sunnbear._core.utils.math_functions import abs_value_difference

from .helpers import SYMMETRIC_DENSITY_NOTE, whole_line_recipes

# Up to this |delta|, with delta = |r + u| - |r| and u = x - c - r, the formula's log-ratio is
# -2*log1p(2*sinh(delta/4)^2 + tanh(|r|/2)*sinh(delta/2)), which keeps full precision next to the root. Beyond it,
# toward the mode the 2 terms after the 1 are large and cancel, and away from it sinh overflows; there the log-ratio is
# -delta - 2*(log1p(e^-|r + u|) - log1p(e^-|r|)), in which delta enters exactly.
_HIGHEST_ABS_DELTA_OF_SINH_FORM = 1.0


class LogisticDensity(Formula):
    """`LogisticDensity` is ``p(x - c) - p(r)``, with ``p(y) = e^-y/(1 + e^-y)^2 = sech(y/2)^2/4``.

    The category's docstring describes the form and its parameters. With ``u = x - c - r`` from `offset_from_root`
    and ``delta = |r + u| - |r|`` from `abs_value_difference`, the formula computes ``p(r)*expm1(D)``, with
    ``D = -2*log1p(2*sinh(delta/4)^2 + tanh(|r|/2)*sinh(delta/2))``, from
    ``cosh(A + B)/cosh(A) = cosh(B) + tanh(A)*sinh(B)``.

    For ``|delta|`` above `_HIGHEST_ABS_DELTA_OF_SINH_FORM`, where that form loses precision,
    ``D = -delta - 2*(log1p(e^-|r + u|) - log1p(e^-|r|))``.
    """

    number = (2, 10, 1, 4)
    name = "Logistic density"
    params = ROOT_AND_DISTANCE_PARAMS
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"\frac{e^{-\x}}{(1 + e^{-\x})^2}"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
            (r"\tmp{\delta}", r"|\param{r} + \tmp{u}| - |\param{r}|"),
            (
                r"\tmp{D}",
                r"-2 \ln\left(1 + 2 \sinh^2\left(\frac{\tmp{\delta}}{4}\right) + "
                r"\tanh\left(\frac{|\param{r}|}{2}\right) \sinh\left(\frac{\tmp{\delta}}{2}\right)\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The logistic density, a bell with exponential tails, shifted down by its value at the root, which lies "
            r"on a flank."
        ),
        notes=(
            r"$\fn{p}$ is the density of the standard logistic distribution, which needs no normalizing constant.",
            LOG_RATIO_NOTE,
            OFFSET_FROM_ROOT_NOTE,
            r"Where $|\tmp{\delta}| > 1$, $\tmp{D} = -\tmp{\delta} - 2 \left(\ln(1 + e^{-|\param{r} + \tmp{u}|}) - "
            r"\ln(1 + e^{-|\param{r}|})\right)$: toward the mode, the 2 terms of $\tmp{D}$ after the 1 are large and "
            r"cancel, and away from it, $\sinh$ overflows.",
            SYMMETRIC_DENSITY_NOTE,
        ),
        param_conditions=DENSITY_PARAM_CONDITIONS,
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        delta = abs_value_difference(r, u)
        log_density_at_root = _log_density(r)
        log_density_at_y = _log_density(r + u)
        if abs(delta) <= _HIGHEST_ABS_DELTA_OF_SINH_FORM:
            log_ratio = -2.0 * math.log1p(
                2.0 * math.sinh(0.25 * delta) ** 2 + math.tanh(0.5 * abs(r)) * math.sinh(0.5 * delta)
            )
        else:
            log_ratio = -delta - 2.0 * (math.log1p(math.exp(-abs(r + u))) - math.log1p(math.exp(-abs(r))))
        return density_difference(log_density_at_root, log_density_at_y, log_ratio)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank."""
        return whole_line_recipes(n_tuples_left=(200, 300))

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_density_param_tuple_valid(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=_log_density(r),
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        # p(0) - p(-1) = 1/4 - e^-1/(1 + e^-1)^2
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 1.0, "d2": 1.5},
            x=0.0,
            c=0.0,
            expected=0.25 - math.exp(-1.0) / (1.0 + math.exp(-1.0)) ** 2,
            rtol=1e-14,
        ),
        # p(-3) - p(-1), with x - c = -3
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 3.0, "d2": 1.5},
            x=-2.5,
            c=0.5,
            expected=math.exp(-3.0) / (1.0 + math.exp(-3.0)) ** 2 - math.exp(-1.0) / (1.0 + math.exp(-1.0)) ** 2,
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float) -> float:
    """Return ``log p(y) = -|y| - 2*log1p(e^-|y|)``, which does not overflow for any finite ``y``."""
    t = abs(y)
    return -t - 2.0 * math.log1p(math.exp(-t))
