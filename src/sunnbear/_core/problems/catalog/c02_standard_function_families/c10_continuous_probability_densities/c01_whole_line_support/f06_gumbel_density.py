"""This formula is the Gumbel density minus its value at the root, ``p(x - c) - p(r)``."""

import math
import sys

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
from sunnbear._core.utils.math_functions import expm1_minus_argument

from .helpers import whole_line_recipes

# This is the logarithm of the largest float64: where ``-y`` exceeds it, ``e^-y`` overflows.
_LOG_LARGEST_FLOAT = math.log(sys.float_info.max)


class GumbelDensity(Formula):
    """`GumbelDensity` is ``p(x - c) - p(r)``, with ``p(y) = exp(-y - e^-y)``, the Gumbel density.

    The density falls doubly exponentially on the left and exponentially on the right of its mode at 0. The category's
    docstring describes the form and its parameters. With ``u = x - c - r`` from `offset_from_root`, the formula
    computes ``p(r)*expm1(D)``, with ``D = -u - e^-r*expm1(-u)`` written as
    ``u*expm1(-r) - e^-r*(expm1(-u) + u)``: next to the mode, the 2 linear terms of the 1st form cancel, and the 2nd
    form keeps full precision.
    """

    number = (2, 10, 1, 6)
    name = "Gumbel density"
    params = ROOT_AND_DISTANCE_PARAMS
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{p}(\x)", r"e^{-\x - e^{-\x}}"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
            (
                r"\tmp{D}",
                r"\tmp{u} \left(e^{-\param{r}} - 1\right) - e^{-\param{r}} \left(e^{-\tmp{u}} - 1 + \tmp{u}\right)",
            ),
        ),
        expression=r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The Gumbel density, a skewed bell that falls doubly exponentially on the left and exponentially on the "
            r"right, shifted down by its value at the root, which lies on either flank."
        ),
        notes=(
            r"$\fn{p}$ is the density of the standard Gumbel distribution, which needs no normalizing constant.",
            LOG_RATIO_NOTE,
            OFFSET_FROM_ROOT_NOTE,
            r"$\tmp{D}$ equals $-\tmp{u} - e^{-\param{r}} (e^{-\tmp{u}} - 1)$; next to the mode, its 2 linear terms "
            r"cancel, and the form of the expression keeps full precision.",
            r"Both flanks: the left one falls doubly exponentially, the right one exponentially.",
            r"On the left flank $\param{r}$ ends at $-10^{0.8}$: further out, the level $\fn{p}(\param{r})$ falls "
            r"below $2^{-1000}$.",
        ),
        param_conditions=DENSITY_PARAM_CONDITIONS,
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        y = r + u
        exp_minus_r = math.exp(-r)
        if -y > _LOG_LARGEST_FLOAT:
            # e^-y overflows, and p(y) lies far below the smallest float
            return density_difference(-r - exp_minus_r, -math.inf, -math.inf)
        else:
            log_ratio = u * math.expm1(-r) - exp_minus_r * expm1_minus_argument(-u)
            return density_difference(-r - exp_minus_r, -y - math.exp(-y), log_ratio)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of both flanks, with ``|r|`` on the left flank up to 10^0.8.

        From ``r = -10^0.85`` on, the level ``p(r)`` lies below ``2^-1000``.
        """
        return whole_line_recipes(
            n_tuples_left=(100, 100), n_tuples_right=(200, 200), highest_log10_r_on_left_flank=0.8
        )

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_density_param_tuple_valid(
            self._compiled_formula(), (r, d1, d2), interval=self.interval_bounds(r, d1, d2), log_level=-r - math.exp(-r)
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        # p(0) - p(1) = e^-1 - e^(-1 - e^-1)
        FormulaTestCase.value(
            params={"r": 1.0, "d1": 1.5, "d2": 2.0},
            x=0.0,
            c=0.0,
            expected=math.exp(-1.0) - math.exp(-1.0 - math.exp(-1.0)),
            rtol=1e-14,
        ),
        # p(-2) - p(-1), with x - c = -2
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 2.0, "d2": 1.5},
            x=-1.5,
            c=0.5,
            expected=math.exp(2.0 - math.exp(2.0)) - math.exp(1.0 - math.exp(1.0)),
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"r": -1.0, "d1": 1.0, "d2": 6.0}),  # the 2nd root, near 1.5, inside
        FormulaTestCase.invalid(params={"r": -7.0, "d1": 0.1, "d2": 0.1}),  # the level exp(7 - e^7), below 2^-1000
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )
