"""This formula is the exponentially modified Gaussian density minus its value at the root, ``p(x - c) - p(r)``."""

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
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamAxis, ParamNotation, ParamRecipe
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


class ExponentiallyModifiedGaussianDensity(Formula):
    """`ExponentiallyModifiedGaussianDensity` is ``p(x - c) - p(r)``, with ``p`` the EMG density.

    ``p(y) = exp(lambda^2/2 - lambda*y)*Phi(y - lambda)`` is the density of a standard normal variable plus an
    exponential one of rate ``lambda``, at ``mu = 0`` and ``sigma = 1``, without its factor ``lambda``; ``Phi`` is the
    CDF of the standard normal distribution.

    The category's docstring describes the form and the other parameters.
    """

    number = (2, 10, 1, 9)
    name = "Exponentially modified Gaussian density"
    stable_id = "nwq05184"
    param_names = ("lambda_", *ROOT_AND_DISTANCE_PARAM_NAMES)

    @staticmethod
    def parametrized_fun(x: float, c: float, lambda_: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        return density_difference(
            exponentially_modified_gaussian_log_density(r, lambda_),
            exponentially_modified_gaussian_log_density(r + u, lambda_),
            exponentially_modified_gaussian_log_density_ratio(u, r, lambda_),
        )

    def interval_bounds(self, lambda_: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 with the root left of the origin, and 2 with the root right of it."""
        return whole_line_recipes(
            shape_axes=(ParamAxis("lambda_", -2.0, 1.0, 0.02, ParamNotation.POW10),),
            left=WholeLineSideSpec(
                n_tuples_before_origin=200,
                n_tuples_past_origin=200,
                remark_before_origin=HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
                remark_past_origin=HARDER_FURTHER_OUT_IN_LEFT_TAIL_REMARK,
            ),
            right=WholeLineSideSpec(
                n_tuples_before_origin=200,
                n_tuples_past_origin=200,
                remark_before_origin="Test problems get harder as the interval extends further into the right tail.",
                remark_past_origin=MODE_RIGHT_OF_ORIGIN_REMARK,
            ),
            is_mode_at_origin=False,
        )

    def is_param_tuple_valid(self, lambda_: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not lambda_ > 0.0:
            return False
        else:
            log_density_at_root = exponentially_modified_gaussian_log_density(r, lambda_)
            return is_distribution_param_tuple_valid(
                self._compiled_formula(),
                (lambda_, r, d1, d2),
                interval=self.interval_bounds(lambda_, r, d1, d2),
                log_density_at_root=log_density_at_root,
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
    definitions = (
        (r"\fn{p}(\x)", r"e^{\param{lambda_} (\param{lambda_} / 2 - \x)} \normalcdf{\x - \param{lambda_}}"),
        (r"\tmp{u}", r"\x - \c - \param{r}"),
        (
            r"\tmp{D}",
            r"-\param{lambda_} \tmp{u} + "
            r"\ln\left(\frac{\normalcdf{\param{r} + \tmp{u} - \param{lambda_}}}"
            r"{\normalcdf{\param{r} - \param{lambda_}}}\right)",
        ),
    )
    expression = r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The exponentially modified Gaussian density, a bell with a long exponential tail on the right, shifted "
        r"down by its value at the root, which lies on either flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the sum of a standard normal and an exponential variable of rate "
        r"$\param{lambda_}$, without its factor $\param{lambda_}$.",
        LOG_DENSITY_RATIO_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        r"The logarithm of the ratio of the 2 values of $\normalcdf{\x}$ is computed with full precision next to the "
        r"root, also far in the left tail of $\normalcdf{\x}$, where $\normalcdf{\x}$ itself underflows; there, the "
        r"large terms of $\ln(\fn{p})$ that cancel are left out.",
        r"The rate $\param{lambda_}$, as statistics references write it; chromatography writes the time constant "
        r"$1 / \param{lambda_}$.",
        r"The recipes split at the origin $\x - \c = 0$, not at the mode, which moves with $\param{lambda_}$.",
    )
    param_conditions = (r"$\param{lambda_} > 0$", *DENSITY_PARAM_CONDITIONS)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
