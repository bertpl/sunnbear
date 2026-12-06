"""This formula is the logistic density minus its value at the root, ``p(x - c) - p(r)``."""

import math

import numba

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    DENSITY_PARAM_CONDITIONS,
    DISTANCE_FROM_ROOT_NOTE,
    LOG_RATIO_NOTE,
    ROOT_AND_BOUND_PARAMS,
    density_difference,
    distance_from_root,
    is_density_param_tuple_valid,
)
from sunnbear._core.problems.core import EffectOfC, Formula, FormulaPresentation, FormulaTestCase, ParamRecipe

from .helpers import SYMMETRIC_DENSITY_NOTE, abs_value_difference, whole_line_recipes

# Below this |y| - |r|, toward the mode, the 2 terms of the formula's log-ratio are large and cancel, while the
# log-ratio itself is not small: there the formula subtracts the 2 logarithms.
_LOWEST_ABS_VALUE_DIFFERENCE_OF_SINH_FORM = -1.0


class LogisticDensity(Formula):
    """`LogisticDensity` is ``p(x - c) - p(r)`` on ``[a, b]``, with ``p(y) = e^-y/(1 + e^-y)^2 = sech(y/2)^2/4``.

    The category's docstring describes the form and its parameters. With ``u = x - c - r`` from `distance_from_root`
    and ``delta = |r + u| - |r|`` from `abs_value_difference`, the formula computes ``p(r)*expm1(D)``, with
    ``D = -2*log1p(2*sinh(delta/4)^2 + tanh(|r|/2)*sinh(delta/2))``, from
    ``cosh(A + B)/cosh(A) = cosh(B) + tanh(A)*sinh(B)``. For ``delta < -1``,
    toward the mode, the 2 terms are large and cancel, while ``D`` is not small: there ``D`` is the difference of the 2
    logarithms.
    """

    number = (2, 10, 1, 4)
    name = "Logistic density"
    params = ROOT_AND_BOUND_PARAMS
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
        interval=r"[\param{a}, \param{b}]",
        summary=(
            r"The logistic density, a bell with exponential tails, shifted down by its value at the root, which lies "
            r"on a flank."
        ),
        notes=(
            r"$\fn{p}$ is the density of the standard logistic distribution, which needs no normalizing constant.",
            LOG_RATIO_NOTE,
            DISTANCE_FROM_ROOT_NOTE,
            r"Where $\tmp{\delta} < -1$, toward the mode, the 2 terms of $\tmp{D}$ after the 1 are large and cancel, "
            r"while $\tmp{D}$ itself is not small: there $\tmp{D}$ is the difference of the 2 logarithms.",
            SYMMETRIC_DENSITY_NOTE,
        ),
        param_conditions=DENSITY_PARAM_CONDITIONS,
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, a: float, b: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = distance_from_root(x, c, r)
        delta = abs_value_difference(r, u)
        log_level = _log_density(r)
        log_density = _log_density(r + u)
        if delta >= _LOWEST_ABS_VALUE_DIFFERENCE_OF_SINH_FORM:
            log_ratio = -2.0 * math.log1p(
                2.0 * math.sinh(0.25 * delta) ** 2 + math.tanh(0.5 * abs(r)) * math.sinh(0.5 * delta)
            )
        else:
            log_ratio = log_density - log_level
        return density_difference(log_level, log_density, log_ratio)

    def interval_bounds(self, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank."""
        return whole_line_recipes(n_tuples_left=(400, 500))

    def is_param_tuple_valid(self, r: float, a: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_density_param_tuple_valid(self._compiled_formula(), (r, a, b), log_level=_log_density(r))

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "a": -3.0, "b": -1.0}, x=-1.0, c=0.5, expected=0.0),  # the root
        # p(0) - p(-1) = 1/4 - e^-1/(1 + e^-1)^2
        FormulaTestCase.value(
            params={"r": -1.0, "a": -2.0, "b": 0.5},
            x=0.0,
            c=0.0,
            expected=0.25 - math.exp(-1.0) / (1.0 + math.exp(-1.0)) ** 2,
            rtol=1e-14,
        ),
        # p(-3) - p(-1), with x - c = -3
        FormulaTestCase.value(
            params={"r": -1.0, "a": -4.0, "b": 0.5},
            x=-2.5,
            c=0.5,
            expected=math.exp(-3.0) / (1.0 + math.exp(-3.0)) ** 2 - math.exp(-1.0) / (1.0 + math.exp(-1.0)) ** 2,
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "a": -0.5, "b": 0.5}),  # a > r
        FormulaTestCase.invalid(params={"r": -1.0, "a": -2.0, "b": 2.0}),  # the 2nd root, at 1, inside
        FormulaTestCase.interval_bounds(params={"r": -1.0, "a": -2.0, "b": 0.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# A module-level function, because numba cannot compile methods.
@numba.njit
def _log_density(y: float) -> float:
    """Return ``log p(y) = -|y| - 2*log1p(e^-|y|)``, which does not overflow for any finite ``y``."""
    t = abs(y)
    return -t - 2.0 * math.log1p(math.exp(-t))
