"""This formula is the Laplace density minus its value at the root, ``p(x - c) - p(r)``, with ``p(u) = exp(-|u|)``."""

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
from sunnbear._core.utils.math_functions import laplace_log_density, laplace_log_density_ratio, offset_from_root

from .helpers import HARDER_FURTHER_OUT_REMARK, SYMMETRIC_DENSITY_NOTE, WholeLineSideSpec, whole_line_recipes


class LaplaceDensity(Formula):
    """`LaplaceDensity` is ``p(x - c) - p(r)``, with ``p(u) = exp(-|u|)``, the Laplace density.

    The category's docstring describes the form and its parameters.
    """

    number = (2, 8, 1, 5)
    name = "Laplace density"
    stable_id = "tpa1fwip"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES
    param_conditions = (DensityParamConditions, DensityRootAwayFromOriginParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        offset = offset_from_root(x, c, r)
        return density_difference(
            laplace_log_density(r), laplace_log_density(r + offset), laplace_log_density_ratio(offset, r)
        )

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank."""
        return whole_line_recipes(
            left=WholeLineSideSpec(
                n_tuples_before_origin=200,
                n_tuples_past_origin=250,
                remark_before_origin=HARDER_FURTHER_OUT_REMARK,
                remark_past_origin=HARDER_FURTHER_OUT_REMARK,
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        return check_distribution_param_tuple_validity(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=laplace_log_density(r),
            needs_root_away_from_origin=True,
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        # p(0) - p(-1) = 1 - e^-1
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 1.0, "d2": 1.5}, x=0.0, c=0.0, expected=-math.expm1(-1.0), rtol=1e-14
        ),
        # p(2) - p(-1), across the mode, with x - c = 2
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 1.0, "d2": 1.9},
            x=2.5,
            c=0.5,
            expected=math.exp(-2.0) - math.exp(-1.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        FormulaTestCase.invalid(
            params={"r": -700.0, "d1": 0.0014285714285714286, "d2": 0.0014285714285714286}
        ),  # the level e^-700, below 2^-1000
        FormulaTestCase.invalid(params={"r": -9e-7, "d1": 1e6, "d2": 0.5}),  # the root closer to 0 than 10^-6
        # f is about -9*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"r": 679.0, "d1": 0.5, "d2": 1e-09}),
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LaplaceDensityPresentation(FormulaPresentation, formula=LaplaceDensity):
    """This class declares what a reader sees of `LaplaceDensity`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = ((r"\fn{p}(\x)", r"e^{-|\x|}"),)
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The Laplace density, 2 exponential flanks that meet at a kink at the mode, shifted down by its value at "
        r"the root, which lies on a flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the standard Laplace distribution without its normalizing constant $1/2$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(r"-(|\param{r} + \Delta| - |\param{r}|)"),
        OFFSET_FROM_ROOT_NOTE,
        SYMMETRIC_DENSITY_NOTE,
        r"On 1 flank the Laplace density is the exponential function, so most of its test problems lie close to those "
        r"of the exponential function; they stay, since the selection of the benchmark suites handles near-duplicates.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
