"""This formula is the Gumbel density minus its value at the root, ``p(x - c) - p(r)``."""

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
from sunnbear._core.utils.math_functions import gumbel_log_density, gumbel_log_density_ratio, offset_from_root

from .helpers import (
    HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
    HARDER_FURTHER_OUT_IN_RIGHT_TAIL_REMARK,
    WholeLineSideSpec,
    whole_line_recipes,
)


class GumbelDensity(Formula):
    """`GumbelDensity` is ``p(x - c) - p(r)``, with ``p(u) = exp(-u - e^-u)``, the Gumbel density.

    The density falls doubly exponentially on the left and exponentially on the right of its mode at 0. The category's
    docstring describes the form and its parameters.
    """

    number = (2, 8, 1, 6)
    name = "Gumbel density"
    stable_id = "b834gc0u"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES
    param_conditions = (DensityParamConditions, DensityRootAwayFromOriginParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        offset = offset_from_root(x, c, r)
        return density_difference(
            gumbel_log_density(r), gumbel_log_density(r + offset), gumbel_log_density_ratio(offset, r)
        )

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes of both flanks.

        From ``r = -10^0.85`` on, the level ``p(r)`` lies below ``2^-1000``.
        """
        return whole_line_recipes(
            left=WholeLineSideSpec(
                n_tuples_before_origin=150,
                n_tuples_past_origin=60,
                remark_before_origin=HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
                remark_past_origin=HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
                highest_log10_r=0.8,
            ),
            right=WholeLineSideSpec(
                n_tuples_before_origin=170,
                n_tuples_past_origin=60,
                remark_before_origin=HARDER_FURTHER_OUT_IN_RIGHT_TAIL_REMARK,
                remark_past_origin=(
                    "The root never lies very far out in the right tail, because the interval would then also hold "
                    "a 2nd root, on the left flank."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        return check_distribution_param_tuple_validity(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=gumbel_log_density(r),
            needs_root_away_from_origin=True,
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
        FormulaTestCase.invalid(params={"r": -9e-7, "d1": 1e6, "d2": 0.5}),  # the root closer to 0 than 10^-6
        # f is about -9*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"r": 679.0, "d1": 0.5, "d2": 1e-09}),
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GumbelDensityPresentation(FormulaPresentation, formula=GumbelDensity):
    """This class declares what a reader sees of `GumbelDensity`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = ((r"\fn{p}(\x)", r"e^{-\x - e^{-\x}}"),)
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The Gumbel density, a skewed bell that falls doubly exponentially on the left and exponentially on the "
        r"right, shifted down by its value at the root, which lies on either flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the standard Gumbel distribution, which needs no normalizing constant.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"\Delta \left(e^{-\param{r}} - 1\right) - e^{-\param{r}} \left(e^{-\Delta} - 1 + \Delta\right)"
        ),
        OFFSET_FROM_ROOT_NOTE,
        r"$D$ also equals $-\Delta - e^{-\param{r}} (e^{-\Delta} - 1)$, but next to the mode, the 2 parts of that form "
        r"that are linear in $\Delta$ cancel. The form that the formula computes keeps full precision there.",
        r"Both flanks: the left one falls doubly exponentially, the right one exponentially.",
        r"On the left flank $\param{r}$ ends at $-10^{0.8}$: further out, the level $\fn{p}(\param{r})$ falls below "
        r"$2^{-1000}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
