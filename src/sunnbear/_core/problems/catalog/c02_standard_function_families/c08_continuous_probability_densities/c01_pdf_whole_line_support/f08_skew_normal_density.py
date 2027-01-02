"""This formula is the skew normal density minus its value at the root, ``p(x - c) - p(r)``."""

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
    skew_normal_log_density,
    skew_normal_log_density_ratio,
)

from .helpers import (
    HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
    HARDER_FURTHER_OUT_IN_RIGHT_TAIL_REMARK,
    MODE_RIGHT_OF_ORIGIN_REMARK,
    WholeLineSideSpec,
    whole_line_recipes,
)


class SkewNormalDensity(Formula):
    """`SkewNormalDensity` is ``p(x - c) - p(r)``, with ``p(u) = exp(-u^2/2)*Phi(alpha*u)``.

    ``Phi`` is the CDF of the standard normal distribution. ``alpha`` is the skewness: the normal density at 0, the
    half-normal density as it grows.

    The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 1, 8)
    name = "Skew normal density"
    stable_id = "gy45z2zy"
    param_names = ("alpha", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (DensityParamConditions, DensityRootAwayFromOriginParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        offset = offset_from_root(x, c, r)
        return density_difference(
            skew_normal_log_density(r, alpha),
            skew_normal_log_density(r + offset, alpha),
            skew_normal_log_density_ratio(offset, r, alpha),
        )

    def interval_bounds(self, alpha: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 with the root left of the origin, and 2 with the root right of it."""
        return whole_line_recipes(
            shape_axes=(ParamAxis("alpha", -1.0, 1.5, 0.02, ParamNotation.POW10),),
            left=WholeLineSideSpec(
                n_tuples_before_origin=180,
                n_tuples_past_origin=180,
                remark_before_origin=HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
                remark_past_origin=HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
            ),
            right=WholeLineSideSpec(
                n_tuples_before_origin=120,
                n_tuples_past_origin=60,
                remark_before_origin=HARDER_FURTHER_OUT_IN_RIGHT_TAIL_REMARK,
                remark_past_origin=MODE_RIGHT_OF_ORIGIN_REMARK,
            ),
            is_mode_at_origin=False,
        )

    def check_param_tuple_validity(self, alpha: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        return check_distribution_param_tuple_validity(
            self._compiled_formula(),
            (alpha, r, d1, d2),
            interval=self.interval_bounds(alpha, r, d1, d2),
            log_density_at_root=skew_normal_log_density(r, alpha),
            needs_root_away_from_origin=True,
        )

    test_cases = (
        FormulaTestCase.value(params={"alpha": 2.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # p(0) - p(-1) at alpha = 0, the normal density: 1/2 - e^(-1/2)/2
        FormulaTestCase.value(
            params={"alpha": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5},
            x=0.0,
            c=0.0,
            expected=-0.5 * math.expm1(-0.5),
            rtol=1e-14,
        ),
        # p(1) - p(-1) at alpha = 1: e^(-1/2)*(Phi(1) - Phi(-1)), with x - c = 1
        FormulaTestCase.value(
            params={"alpha": 1.0, "r": -1.0, "d1": 1.0, "d2": 1.5},
            x=1.5,
            c=0.5,
            expected=math.exp(-0.5) * math.erf(math.sqrt(0.5)),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"alpha": 0.0, "r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        # the density at the root is below 2^-1000
        FormulaTestCase.invalid(params={"alpha": 50.0, "r": -1.5, "d1": 1.0, "d2": 0.5}),
        # the root closer to 0 than 10^-6
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": -9e-7, "d1": 1e6, "d2": 0.5}),
        # f is about -7*10^-304 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"alpha": 2.0, "r": 37.0, "d1": 0.5, "d2": 1e-09}),
        FormulaTestCase.interval_bounds(params={"alpha": 2.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SkewNormalDensityPresentation(FormulaPresentation, formula=SkewNormalDensity):
    """This class declares what a reader sees of `SkewNormalDensity`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning="The skewness: the normal density at 0, the half-normal density as it grows.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = ((r"\fn{p}(\x)", r"e^{-\x^2/2} \normalcdf{\param{alpha} \x}"),)
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The skew normal density, a Gaussian bell skewed to the right, shifted down by its value at the root, "
        r"which lies on either flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the skew normal distribution without its normalizing constant 2 / $\sqrt{2 \pi}$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"-\frac{1}{2} \Delta (2 \param{r} + \Delta) + \ln\left(\frac{\normalcdf{\param{alpha} (\param{r} + "
            r"\Delta)}}{\normalcdf{\param{alpha} \param{r}}}\right)"
        ),
        OFFSET_FROM_ROOT_NOTE,
        r"The logarithm of the ratio of the 2 values of $\normalcdf{\x}$ is computed with full precision next to the "
        r"root, also far in the left tail of $\normalcdf{\x}$, where $\normalcdf{\x}$ itself underflows.",
        r"The normal density, at $\param{alpha} = 0$, is not on the logarithmic axis of $\param{alpha}$; it has a "
        r"formula of its own.",
        r"The recipes split at the origin $\x - \c = 0$, where a distance of 1 puts a bound, not at the mode, which "
        r"moves with $\param{alpha}$.",
        r"$\param{alpha}$ ends at $10^{1.5}$, where the left flank's level falls below $2^{-1000}$ for most "
        r"$\param{r}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
