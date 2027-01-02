"""This formula is the logistic density minus its value at the root, ``p(x - c) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    DensityParamConditions,
    DensityRootAwayFromOriginParamConditions,
    check_distribution_param_tuple_validity,
    density_difference,
    interval_around_root,
    log_density_ratio_note,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import logistic_log_density, logistic_log_density_ratio, offset_from_root

from .helpers import HARDER_FURTHER_OUT_REMARK, SYMMETRIC_DENSITY_NOTE, WholeLineSideSpec, whole_line_recipes


class LogisticDensity(Formula):
    """`LogisticDensity` is ``p(x - c) - p(r)``, with ``p(u) = e^-u/(1 + e^-u)^2 = sech(u/2)^2/4``.

    The category's docstring describes the form and its parameters.
    """

    number = (2, 8, 1, 4)
    name = "Logistic density"
    stable_id = "kv8eb3om"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES
    param_conditions = (DensityParamConditions, DensityRootAwayFromOriginParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        offset = offset_from_root(x, c, r)
        return density_difference(
            logistic_log_density(r), logistic_log_density(r + offset), logistic_log_density_ratio(offset, r)
        )

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank."""
        return whole_line_recipes(
            left=WholeLineSideSpec(
                n_tuples_before_origin=200,
                n_tuples_past_origin=100,
                remark_before_origin=HARDER_FURTHER_OUT_REMARK,
                remark_past_origin=HARDER_FURTHER_OUT_REMARK,
                highest_log10_r=2.5,
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        return check_distribution_param_tuple_validity(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=logistic_log_density(r),
            needs_root_away_from_origin=True,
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
        FormulaTestCase.invalid(params={"r": 1000.0, "d1": 1.0, "d2": 0.5}),  # the density at the root is below 2^-1000
        FormulaTestCase.invalid(params={"r": -9e-7, "d1": 1e6, "d2": 0.5}),  # the root closer to 0 than 10^-6
        # f is about -9*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"r": 679.0, "d1": 0.5, "d2": 1e-09}),
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogisticDensityPresentation(FormulaPresentation, formula=LogisticDensity):
    """This class declares what a reader sees of `LogisticDensity`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = ((r"\fn{p}(\x)", r"\frac{e^{-\x}}{(1 + e^{-\x})^2}"),)
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The logistic density, a bell with exponential tails, shifted down by its value at the root, which lies "
        r"on a flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the standard logistic distribution, which needs no normalizing constant.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"-2 \ln\left(1 + 2 \sinh^2\left(\frac{\delta}{4}\right) + \tanh\left(\frac{|\param{r}|}{2}\right) "
            r"\sinh\left(\frac{\delta}{2}\right)\right)",
            symbol_definitions=((r"\delta", r"|\param{r} + \Delta| - |\param{r}|"),),
        ),
        OFFSET_FROM_ROOT_NOTE,
        r"Where $|\delta| > 1$, $D = -\delta - 2 \left(\ln(1 + e^{-|\param{r} + \Delta|}) - \ln(1 + "
        r"e^{-|\param{r}|})\right)$. In the other form of $D$, the 2 terms after the 1 inside the logarithm are large "
        r"there: toward the mode, they cancel, and away from it, $\sinh$ overflows.",
        SYMMETRIC_DENSITY_NOTE,
        r"$\param{r}$ ends at $-10^{2.5}$, because from $-10^{2.85}$ on, the level $\fn{p}(\param{r})$ falls below "
        r"$2^{-1000}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
