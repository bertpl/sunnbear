"""This formula is the exponentially modified Gaussian density minus its value at the root, ``p(x - c) - p(r)``."""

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
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    exponentially_modified_gaussian_log_density,
    exponentially_modified_gaussian_log_density_ratio,
    offset_from_root,
)

from .helpers import (
    HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
    MODE_RIGHT_OF_ORIGIN_REMARK,
    WholeLineSideSpec,
    whole_line_recipes,
)


class ExponentiallyModifiedGaussianDensityParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `ExponentiallyModifiedGaussianDensity`."""

    LAMBDA_IS_POSITIVE = r"$\param{lambda_} > 0$"


class ExponentiallyModifiedGaussianDensity(Formula):
    """`ExponentiallyModifiedGaussianDensity` is ``p(x - c) - p(r)``, with ``p`` the EMG density.

    ``p(u) = exp(lambda^2/2 - lambda*u)*Phi(u - lambda)`` is the density of a standard normal variable plus an
    exponential one of rate ``lambda``, at ``mu = 0`` and ``sigma = 1``, without its factor ``lambda``; ``Phi`` is the
    CDF of the standard normal distribution.

    The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 1, 9)
    name = "Exponentially modified Gaussian density"
    stable_id = "nwq05184"
    param_names = ("lambda_", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (
        ExponentiallyModifiedGaussianDensityParamConditions,
        DensityParamConditions,
        DensityRootAwayFromOriginParamConditions,
    )

    @staticmethod
    def parametrized_fun(x: float, c: float, lambda_: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        offset = offset_from_root(x, c, r)
        return density_difference(
            exponentially_modified_gaussian_log_density(r, lambda_),
            exponentially_modified_gaussian_log_density(r + offset, lambda_),
            exponentially_modified_gaussian_log_density_ratio(offset, r, lambda_),
        )

    def interval_bounds(self, lambda_: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 with the root left of the origin, and 2 with the root right of it."""
        return whole_line_recipes(
            shape_axes=(ParamAxis("lambda_", -2.0, 1.0, 0.02, ParamNotation.POW10),),
            left=WholeLineSideSpec(
                n_tuples_before_origin=180,
                n_tuples_past_origin=180,
                remark_before_origin=HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
                remark_past_origin=HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
            ),
            right=WholeLineSideSpec(
                n_tuples_before_origin=300,
                n_tuples_past_origin=90,
                remark_before_origin="Test problems get harder as the interval extends further into the right tail.",
                remark_past_origin=MODE_RIGHT_OF_ORIGIN_REMARK,
            ),
            is_mode_at_origin=False,
        )

    def check_param_tuple_validity(self, lambda_: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ExponentiallyModifiedGaussianDensityParamConditions
        if not lambda_ > 0.0:
            return ParamTupleValidity.new_invalid(conditions.LAMBDA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (lambda_, r, d1, d2),
                interval=self.interval_bounds(lambda_, r, d1, d2),
                log_density_at_root=exponentially_modified_gaussian_log_density(r, lambda_),
                needs_root_away_from_origin=True,
            )

    test_cases = (
        FormulaTestCase.value(params={"lambda_": 1.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # p(1) - p(-1) at lambda = 1: e^(-1/2)*Phi(0) - e^(3/2)*Phi(-2)
        FormulaTestCase.value(
            params={"lambda_": 1.0, "r": -1.0, "d1": 1.0, "d2": 1.5},
            x=1.5,
            c=0.5,
            expected=0.5 * math.exp(-0.5) - math.exp(1.5) * 0.5 * math.erfc(math.sqrt(2.0)),
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"lambda_": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5}),
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": -1.0, "d1": 1.0, "d2": 6.0}),  # the 2nd root, inside
        # the density at the root is below 2^-1000
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": 1000.0, "d1": 1.0, "d2": 0.5}),
        # the root closer to 0 than 10^-6
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": -9e-7, "d1": 1e6, "d2": 0.5}),
        # f is about 8*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": -37.0, "d1": 0.5, "d2": 1e-06}),
        FormulaTestCase.interval_bounds(params={"lambda_": 1.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ExponentiallyModifiedGaussianDensityPresentation(
    FormulaPresentation, formula=ExponentiallyModifiedGaussianDensity
):
    """This class declares what a reader sees of `ExponentiallyModifiedGaussianDensity`."""

    param_presentations = (
        ParamPresentation(
            "lambda_",
            latex_symbol=r"\lambda",
            meaning=(
                "The rate of the exponential variable added to a standard normal one: a long right tail for a small "
                "value, the normal density as it grows."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = ((r"\fn{p}(\x)", r"e^{\param{lambda_} (\param{lambda_} / 2 - \x)} \normalcdf{\x - \param{lambda_}}"),)
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The exponentially modified Gaussian density, a bell with a long exponential tail on the right, shifted "
        r"down by its value at the root, which lies on either flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the sum of a standard normal and an exponential variable of rate "
        r"$\param{lambda_}$, without its factor $\param{lambda_}$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"-\param{lambda_} \Delta + \ln\left(\frac{\normalcdf{\param{r} + \Delta - "
            r"\param{lambda_}}}{\normalcdf{\param{r} - \param{lambda_}}}\right)"
        ),
        OFFSET_FROM_ROOT_NOTE,
        r"The logarithm of the ratio of the 2 values of $\normalcdf{\x}$ is computed with full precision next to the "
        r"root, also far in the left tail of $\normalcdf{\x}$, where $\normalcdf{\x}$ itself underflows; there, the "
        r"large terms of $\ln(\fn{p})$ that cancel are left out.",
        r"The rate $\param{lambda_}$, as statistics references write it; chromatography writes the time constant $1 / "
        r"\param{lambda_}$.",
        r"The recipes split at the origin $\x - \c = 0$, not at the mode, which moves with $\param{lambda_}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
