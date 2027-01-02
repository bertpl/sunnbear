"""This formula is the skew normal CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_DIFFERENCE_NOTE,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    CDFParamConditions,
    check_distribution_param_tuple_validity,
    interval_around_root,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    offset_from_root,
    skew_normal_cdf_difference,
    skew_normal_log_normalized_density,
)

from .helpers import WholeLineRecipeRemarks, WholeLineRecipeTupleCounts, WholeLineSideSpec, whole_line_recipes


class SkewNormalCDF(Formula):
    """`SkewNormalCDF` is ``F(x - c) - F(r)``, with ``F(u) = Phi(u) - 2*T(u, alpha)`` the skew normal CDF.

    ``Phi`` is the CDF of the standard normal distribution and ``T`` Owen's T function. ``alpha`` is the skewness: ``F``
    is the normal CDF at ``alpha = 0``, and approaches the CDF of the half-normal distribution as ``alpha`` grows.

    The category's docstring describes the form and the other parameters.
    """

    number = (2, 9, 1, 8)
    name = "Skew normal CDF"
    stable_id = "g77el4zs"
    param_names = ("alpha", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (CDFParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(x - c) - F(r)`` with `skew_normal_cdf_difference`."""
        return skew_normal_cdf_difference(offset_from_root(x, c, r), r, alpha)

    def interval_bounds(self, alpha: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes on each side of the origin."""
        near_linear_remark = (
            "The interval is so narrow that the CDF is nearly straight, except at the strongest skew, where it can be "
            "clearly curved."
        )
        return whole_line_recipes(
            shape_axes=(ParamAxis("alpha", -1.0, 1.5, 0.1, ParamNotation.POW10),),
            left=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=100, body=66, tail=100, step=100),
                remarks=WholeLineRecipeRemarks(
                    near_linear=near_linear_remark,
                    body="Over the interval, the CDF ranges from nearly straight to strongly curved. With strong skew, "
                    "the root can already lie far out in the left tail, which makes test problems much harder.",
                    tail="Test problems get harder further out and with stronger skew.",
                    step="The interval ranges from narrow to so wide that the CDF looks like a step. Wider intervals "
                    "and stronger skew are harder.",
                ),
            ),
            right=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=100, body=66, tail=100, step=100),
                remarks=WholeLineRecipeRemarks(near_linear=near_linear_remark),
            ),
            origin_name="the origin",
        )

    def check_param_tuple_validity(self, alpha: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        return check_distribution_param_tuple_validity(
            self._compiled_formula(),
            (alpha, r, d1, d2),
            interval=self.interval_bounds(alpha, r, d1, d2),
            is_cdf=True,
            log_density_at_root=skew_normal_log_normalized_density(r, alpha),
        )

    test_cases = (
        FormulaTestCase.value(params={"alpha": 2.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # F(0) - F(-1) at alpha = 0, the normal CDF: erf(1/sqrt(2))/2
        FormulaTestCase.value(
            params={"alpha": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5},
            x=0.0,
            c=0.0,
            expected=0.5 * math.erf(math.sqrt(0.5)),
            rtol=1e-14,
        ),
        # F(-4) - F(-5) at alpha = 1, where F = Phi^2, in the left tail, with x - c = -4
        FormulaTestCase.value(
            params={"alpha": 1.0, "r": -5.0, "d1": 0.5, "d2": 0.5},
            x=-3.5,
            c=0.5,
            expected=0.25 * (math.erfc(4.0 * math.sqrt(0.5)) ** 2 - math.erfc(5.0 * math.sqrt(0.5)) ** 2),
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        # the density at the root, about e^-800*Phi(-40), below 2^-1000
        FormulaTestCase.invalid(params={"alpha": 1.0, "r": -40.0, "d1": 0.5, "d2": 0.5}),
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": -1.5, "d1": 1e-20, "d2": 0.5}),
        # f is about -2*10^-303 at the lower bound and 2*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": 1e-302, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"alpha": 2.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SkewNormalCDFPresentation(FormulaPresentation, formula=SkewNormalCDF):
    """This class declares what a reader sees of `SkewNormalCDF`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning="The skewness: the normal distribution at 0, the half-normal distribution as it grows.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{T}(\x)", r"\frac{1}{2 \pi} \int_0^{\param{alpha}} \frac{e^{-\x^2 (1 + t^2) / 2}}{1 + t^2} \, dt"),
        (r"\fn{F}(\x)", r"\normalcdf{\x} - 2 \fn{T}(\x)"),
    )
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The skew normal CDF, whose left tail falls off faster than that of the normal CDF, shifted down by its "
        "value at the root."
    )
    notes = (
        r"$\fn{T}$ is Owen's T function at $\param{alpha}$, and $\fn{F}$ the CDF of the skew normal distribution.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        r"Left of 0, where the 2 terms of $\fn{F}$ nearly cancel, $\fn{F}$ is computed from an integral of positive "
        r"terms over the upper tail of the normal density.",
        OFFSET_FROM_ROOT_NOTE,
        r"The normal CDF, at $\param{alpha} = 0$, is not on the logarithmic axis of $\param{alpha}$; it has a formula "
        r"of its own.",
        r"The recipes split at the origin $\x - \c = 0$, not at the median, which moves with $\param{alpha}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
