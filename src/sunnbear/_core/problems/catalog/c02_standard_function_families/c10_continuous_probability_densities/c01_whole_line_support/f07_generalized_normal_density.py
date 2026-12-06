"""This formula is the generalized normal density minus its value at the root, ``p(x - c) - p(r)``."""

import math
import sys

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
from sunnbear._core.utils.math_functions import abs_value_difference

from .helpers import SYMMETRIC_DENSITY_NOTE, whole_line_recipes

# Where ``beta*log|y|`` exceeds this value, ``|y|^beta`` overflows.
_LOG_LARGEST_FLOAT = math.log(sys.float_info.max)

# Where the exponent ``beta*log1p(delta/|r|)`` reaches this value, with ``delta = |r + u| - |r|`` and
# ``u = x - c - r``, ``|r + u|^beta`` is more than e times ``|r|^beta``: the formula then subtracts the 2 log-densities,
# which differ enough to lose no precision, and never calls ``expm1`` with an exponent that could overflow.
_HIGHEST_EXPONENT_OF_EXPM1_FORM = 1.0


class GeneralizedNormalDensity(Formula):
    """`GeneralizedNormalDensity` is ``p(x - c) - p(r)``, with ``p(y) = exp(-|y|^beta)``.

    ``beta`` is the exponent:

    - a cusp below 1;
    - the Laplace density at 1;
    - the normal density at 2;
    - a flat top as it grows.

    The category's docstring describes the form and the other parameters. With ``u = x - c - r`` from
    `offset_from_root` and ``delta = |r + u| - |r|`` from `abs_value_difference`, the formula computes
    ``p(r)*expm1(D)``, with ``D = -|r|^beta*expm1(beta*log1p(delta/|r|))``; at the mode, where ``delta/|r| = -1``,
    ``D = |r|^beta``.

    Where ``|r + u|^beta`` exceeds ``e*|r|^beta``, ``D`` is the difference of the 2 log-densities.
    """

    number = (2, 10, 1, 7)
    name = "Generalized normal density"
    params = (
        FormulaParam(
            "beta",
            latex_symbol=r"\beta",
            meaning="The exponent: a flat top as it grows, a cusp at the mode below 1.",
        ),
        *ROOT_AND_DISTANCE_PARAMS,
    )
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"e^{-|\x|^{\param{beta}}}"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
            (r"\tmp{\delta}", r"|\param{r} + \tmp{u}| - |\param{r}|"),
            (
                r"\tmp{D}",
                r"-|\param{r}|^{\param{beta}} \left(\left(1 + \frac{\tmp{\delta}}{|\param{r}|}\right)^{\param{beta}} "
                r"- 1\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The generalized normal density, a bell with a cusp, a rounded top or a flat top by its exponent, shifted "
            r"down by its value at the root, which lies on a flank."
        ),
        notes=(
            r"$\fn{p}$ is the density of the generalized normal distribution without its normalizing constant.",
            LOG_RATIO_NOTE,
            OFFSET_FROM_ROOT_NOTE,
            r"Where $(1 + \tmp{\delta} / |\param{r}|)^{\param{beta}} > e$, away from the root, $\tmp{D}$ is the "
            r"difference of the 2 logarithms.",
            SYMMETRIC_DENSITY_NOTE,
            r"Named cases on the axis of $\param{beta}$: the Laplace density at 1 and the normal density at 2, each "
            r"also a formula of its own.",
            r"$\param{beta}$ ends at $2^{8}$, which keeps the flat top in float64 for every $\param{r}$.",
        ),
        param_conditions=(r"$\param{beta} > 0$", *DENSITY_PARAM_CONDITIONS),
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        log_density_at_root = _log_density(r, beta)
        log_density_at_y = _log_density(r + u, beta)
        relative_change = abs_value_difference(r, u) / abs(r)
        if relative_change <= -1.0:
            log_ratio = -log_density_at_root  # r + u = 0, the mode
        elif beta * math.log1p(relative_change) < _HIGHEST_EXPONENT_OF_EXPM1_FORM:
            log_ratio = log_density_at_root * math.expm1(beta * math.log1p(relative_change))
        else:
            log_ratio = log_density_at_y - log_density_at_root
        return density_difference(log_density_at_root, log_density_at_y, log_ratio)

    def interval_bounds(self, beta: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank."""
        return whole_line_recipes(
            shape_axes=(ParamAxis("beta", -3.0, 8.0, 0.05, ParamNotation.POW2),), n_tuples_left=(300, 600)
        )

    def is_param_tuple_valid(self, beta: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not beta > 0.0:
            return False
        else:
            log_density_at_root = _log_density(r, beta)
            return is_density_param_tuple_valid(
                self._compiled_formula(),
                (beta, r, d1, d2),
                interval=self.interval_bounds(beta, r, d1, d2),
                log_density_at_root=log_density_at_root,
            )

    test_cases = (
        FormulaTestCase.value(params={"beta": 3.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # p(0) - p(-1) at beta = 3: 1 - e^-1
        FormulaTestCase.value(
            params={"beta": 3.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, x=0.0, c=0.0, expected=-math.expm1(-1.0), rtol=1e-14
        ),
        # p(-2) - p(-1) at beta = 3, with x - c = -2
        FormulaTestCase.value(
            params={"beta": 3.0, "r": -1.0, "d1": 2.0, "d2": 1.5},
            x=-1.5,
            c=0.5,
            expected=math.exp(-8.0) - math.exp(-1.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"beta": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5}),
        FormulaTestCase.invalid(params={"beta": 3.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"beta": 3.0, "r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        FormulaTestCase.interval_bounds(params={"beta": 3.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Helpers
# ==================================================================================================
# This function is module-level, because numba cannot compile methods.
@numba.njit
def _log_density(y: float, beta: float) -> float:
    """Return ``log p(y) = -|y|^beta``, or minus infinity where the power overflows.

    The function checks for the overflow itself, because without numba's compilation, Python's power raises there.
    """
    t = abs(y)
    if t > 0.0 and beta * math.log(t) > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        return -(t**beta)
