"""This formula is the Cauchy CDF minus its value at the root, ``F(x - c) - F(r)``."""

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    CDFParamConditions,
    check_distribution_param_tuple_validity,
    interval_around_root,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import cauchy_cdf_difference, cauchy_log_normalized_density, offset_from_root

from .helpers import (
    SYMMETRIC_DISTRIBUTION_NOTE,
    WholeLineRecipeRemarks,
    WholeLineRecipeTupleCounts,
    WholeLineSideSpec,
    whole_line_recipes,
)


class CauchyCDF(Formula):
    """`CauchyCDF` is ``F(x - c) - F(r)``, with ``F(u) = 1/2 + arctan(u)/pi``, the standard Cauchy CDF.

    The category's docstring describes the form and its parameters.
    """

    number = (2, 9, 1, 3)
    name = "Cauchy CDF"
    stable_id = "tylj7h6f"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES
    param_conditions = (CDFParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(x - c) - F(r)`` with `cauchy_cdf_difference`."""
        return cauchy_cdf_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes left of the median."""
        return whole_line_recipes(
            left=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=75, body=50, tail=80, step=75),
                remarks=WholeLineRecipeRemarks(tail="Test problems get harder with wider intervals."),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        return check_distribution_param_tuple_validity(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            is_cdf=True,
            log_density_at_root=cauchy_log_normalized_density(r),
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        # F(1) - F(-1) = 2*arctan(1)/pi, with x - c = 1
        FormulaTestCase.value(params={"r": -1.0, "d1": 1.0, "d2": 2.5}, x=1.5, c=0.5, expected=0.5, rtol=1e-14),
        # F(-1000) - F(-2000), in the left tail, where 1 + r*(r + offset) is large: (arctan(1/1000) - arctan(1/2000))/pi
        FormulaTestCase.value(
            params={"r": -2000.0, "d1": 0.1, "d2": 0.6},
            x=-1000.0,
            c=0.0,
            expected=0.00015915485025157354,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        # the density at the root, about 1/(pi*r^2) = 3e-321, below 2^-1000
        FormulaTestCase.invalid(params={"r": -1e160, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"r": -1.5, "d1": 1e-20, "d2": 0.5}),  # the lower bound rounds to the root
        # f is about -2*10^-303 at the lower bound and 2*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"r": 1e-302, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class CauchyCDFPresentation(FormulaPresentation, formula=CauchyCDF):
    """This class declares what a reader sees of `CauchyCDF`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = ((r"\fn{F}(\x)", r"\frac{1}{2} + \frac{1}{\pi} \arctan(\x)"),)
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = r"The Cauchy CDF, whose tails fall off only as $1 / |\x|$, shifted down by its value at the root."
    notes = (
        r"$\fn{F}$ is the CDF of the standard Cauchy distribution.",
        ROOT_MOVES_BY_C_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        r"The difference of the 2 arctangents is computed as the angle of the point $(1 + \param{r} (\param{r} + "
        r"\Delta), \Delta)$, divided by $\pi$, which keeps full precision next to the root, where $\Delta$ is small.",
        SYMMETRIC_DISTRIBUTION_NOTE,
        r"The Cauchy CDF is the CDF of Student's t distribution at $\nu = 1$; it has a formula of its own because a "
        r"reader looks for it by name.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
