"""This formula is the Cauchy density minus its value at the root, ``p(x - c) - p(r)``, with ``p(u) = 1/(1 + u^2)``."""

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    DensityParamConditions,
    DensityRootAwayFromOriginParamConditions,
    check_distribution_param_tuple_validity,
    interval_around_root,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import cauchy_density_difference, cauchy_log_density, offset_from_root

from .helpers import (
    SYMMETRIC_DENSITY_NOTE,
    WholeLineSideSpec,
    whole_line_recipes,
)


class CauchyDensity(Formula):
    """`CauchyDensity` is ``p(x - c) - p(r)``, with ``p(u) = 1/(1 + u^2)``, the Cauchy density.

    The category's docstring describes the form and its parameters.

    With ``offset = x - c - r`` from `offset_from_root`, the formula computes the difference of the 2 values of
    ``p`` as 1 fraction, by `cauchy_density_difference`.
    """

    number = (2, 8, 1, 3)
    name = "Cauchy density"
    stable_id = "n1v88l1p"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES
    param_conditions = (DensityParamConditions, DensityRootAwayFromOriginParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as 1 fraction."""
        offset = offset_from_root(x, c, r)
        return cauchy_density_difference(offset, r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank."""
        remark = (
            f"{HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK} "
            "Moving the root further out than in these test problems hardly changes the difficulty."
        )
        return whole_line_recipes(
            left=WholeLineSideSpec(
                n_tuples_before_origin=200,
                n_tuples_past_origin=120,
                remark_before_origin=remark,
                remark_past_origin=remark,
                highest_log10_r=3.0,
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        return check_distribution_param_tuple_validity(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=cauchy_log_density(r),
            needs_root_away_from_origin=True,
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        FormulaTestCase.value(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, x=0.0, c=0.0, expected=0.5),  # p(0) - p(-1)
        # p(-3) - p(-1), with x - c = -3
        FormulaTestCase.value(params={"r": -1.0, "d1": 3.0, "d2": 1.5}, x=-2.5, c=0.5, expected=0.1 - 0.5, rtol=1e-14),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        FormulaTestCase.invalid(params={"r": 1e200, "d1": 1.0, "d2": 0.5}),  # the density at the root is below 2^-1000
        FormulaTestCase.invalid(params={"r": -9e-7, "d1": 1e6, "d2": 0.5}),  # the root closer to 0 than 10^-6
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class CauchyDensityPresentation(FormulaPresentation, formula=CauchyDensity):
    """This class declares what a reader sees of `CauchyDensity`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = ((r"\fn{p}(\x)", r"\frac{1}{1 + \x^2}"),)
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The Cauchy density, a bell with tails that fall as $1 / \x^2$, shifted down by its value at the root, "
        r"which lies on a flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the standard Cauchy distribution without its normalizing constant $1 / \pi$.",
        ROOT_MOVES_BY_C_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        r"$f$ is computed as the fraction $$-\frac{\Delta (2 \param{r} + \Delta)}{(1 + \param{r}^2) (1 + (\param{r} + "
        r"\Delta)^2)},$$ which keeps full precision next to the root, where $\Delta$ is small.",
        SYMMETRIC_DENSITY_NOTE,
        r"The Cauchy density is Student's t density at $\nu = 1$; it has a formula of its own because a reader looks "
        r"for it by name.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
