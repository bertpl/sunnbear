"""This formula is the normal density minus its value at the root, ``p(x - c) - p(r)``, with ``p(y) = exp(-y^2/2)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    DENSITY_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    LOG_DENSITY_RATIO_NOTE,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    density_difference,
    interval_around_root,
    is_distribution_param_tuple_valid,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import normal_log_density, normal_log_density_ratio, offset_from_root

from .helpers import HARDER_FURTHER_OUT_REMARK, SYMMETRIC_DENSITY_NOTE, WholeLineSideSpec, whole_line_recipes


class NormalDensity(Formula):
    """`NormalDensity` is ``p(x - c) - p(r)``, with ``p(y) = exp(-y^2/2)``, the normal density.

    The category's docstring describes the form and its parameters.
    """

    number = (2, 10, 1, 1)
    name = "Normal density"
    stable_id = "aq8a4bsp"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        return density_difference(normal_log_density(r), normal_log_density(r + u), normal_log_density_ratio(u, r))

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank.

        From ``r = -10^1.58`` on, the level ``p(r)`` lies below ``2^-1000``; the recipes end a few steps earlier, at the
        rounder exponent 1.5.
        """
        return whole_line_recipes(
            left=WholeLineSideSpec(
                n_tuples_before_origin=200,
                n_tuples_past_origin=500,
                remark_before_origin=HARDER_FURTHER_OUT_REMARK,
                remark_past_origin=HARDER_FURTHER_OUT_REMARK,
                highest_log10_r=1.5,
            ),
        )

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_distribution_param_tuple_valid(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=normal_log_density(r),
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        # p(0) - p(-1) = 1 - exp(-1/2)
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 1.0, "d2": 1.5}, x=0.0, c=0.0, expected=-math.expm1(-0.5), rtol=1e-14
        ),
        # p(-3) - p(-1), with x - c = -3
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 3.0, "d2": 1.5},
            x=-2.5,
            c=0.5,
            expected=math.exp(-4.5) - math.exp(-0.5),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        FormulaTestCase.invalid(params={"r": -40.0, "d1": 0.025, "d2": 0.025}),  # the level exp(-800), below 2^-1000
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class NormalDensityPresentation(FormulaPresentation, formula=NormalDensity):
    """This class declares what a reader sees of `NormalDensity`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = (
        (r"\fn{p}(\x)", r"e^{-\x^2/2}"),
        (r"\tmp{u}", r"\x - \c - \param{r}"),
        (r"\tmp{D}", r"-\frac{1}{2} \tmp{u} (2 \param{r} + \tmp{u})"),
    )
    expression = r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = r"The normal density, a Gaussian bell, shifted down by its value at the root, which lies on a flank."
    notes = (
        r"$\fn{p}$ is the density of the standard normal distribution without its normalizing constant "
        r"$1 / \sqrt{2 \pi}$.",
        LOG_DENSITY_RATIO_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        SYMMETRIC_DENSITY_NOTE,
        r"$\param{r}$ ends at $-10^{1.5}$, a round exponent: from $-10^{1.58}$ on, the level $\fn{p}(\param{r})$ "
        r"falls below $2^{-1000}$.",
    )
    param_conditions = DENSITY_PARAM_CONDITIONS
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
