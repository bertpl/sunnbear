"""This formula is the exponentially modified Gaussian CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_DIFFERENCE_NOTE,
    CDF_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    interval_around_root,
    is_distribution_param_tuple_valid,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamAxis, ParamNotation, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    exponentially_modified_gaussian_cdf_difference,
    exponentially_modified_gaussian_log_normalized_density,
    offset_from_root,
)

from .helpers import WholeLineRecipeRemarks, WholeLineRecipeTupleCounts, WholeLineSideSpec, whole_line_recipes


class ExponentiallyModifiedGaussianCDF(Formula):
    """`ExponentiallyModifiedGaussianCDF` is ``F(x - c) - F(r)``, with ``F`` the CDF of the EMG distribution.

    The EMG distribution is that of the sum of a standard normal and an exponential variable of rate ``lambda``, and
    ``F(y) = Phi(y) - exp(lambda^2/2 - lambda*y)*Phi(y - lambda)``, with ``Phi`` the CDF of the standard normal
    distribution. The category's docstring describes the form and the other parameters.
    """

    number = (2, 11, 1, 9)
    name = "Exponentially modified Gaussian CDF"
    stable_id = "k1z4w9c5"
    param_names = ("lambda_", *ROOT_AND_DISTANCE_PARAM_NAMES)

    @staticmethod
    def parametrized_fun(x: float, c: float, lambda_: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + u) - F(r)`` with the EMG CDF difference, ``u`` the offset of ``x`` from the root."""
        return exponentially_modified_gaussian_cdf_difference(offset_from_root(x, c, r), r, lambda_)

    def interval_bounds(self, lambda_: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes on each side of the origin; a presentation note gives where the right tail ends."""
        return whole_line_recipes(
            shape_axes=(ParamAxis("lambda_", -2.0, 1.0, 0.1, ParamNotation.POW10),),
            left=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=100, body=66, tail=100, step=100),
                remarks=WholeLineRecipeRemarks(root_position_text_of_tail="in the left tail, from its edge to far out"),
            ),
            right=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=100, body=66, tail=200, step=100),
                highest_log10_r_of_tail=2.0,
                remarks=WholeLineRecipeRemarks(tail="Test problems get harder further out in the tail."),
            ),
            origin_name="the origin",
        )

    def is_param_tuple_valid(self, lambda_: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not lambda_ > 0.0:
            return False
        else:
            return is_distribution_param_tuple_valid(
                self._compiled_formula(),
                (lambda_, r, d1, d2),
                interval=self.interval_bounds(lambda_, r, d1, d2),
                log_density_at_root=exponentially_modified_gaussian_log_normalized_density(r, lambda_),
            )

    test_cases = (
        FormulaTestCase.value(params={"lambda_": 1.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # F(1) - F(-1) at lambda = 1: Phi(1) - e^-0.5*Phi(0) - Phi(-1) + e^1.5*Phi(-2), with x - c = 1
        FormulaTestCase.value(
            params={"lambda_": 1.0, "r": -1.0, "d1": 1.0, "d2": 2.5},
            x=1.5,
            c=0.5,
            expected=(
                math.erf(math.sqrt(0.5)) - 0.5 * math.exp(-0.5) + 0.5 * math.exp(1.5) * math.erfc(math.sqrt(2.0))
            ),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"lambda_": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5}),
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        # the density at the root, about e^-800, below 2^-1000
        FormulaTestCase.invalid(params={"lambda_": 1.0, "r": -40.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"lambda_": 1.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ExponentiallyModifiedGaussianCDFPresentation(FormulaPresentation, formula=ExponentiallyModifiedGaussianCDF):
    """This class declares what a reader sees of `ExponentiallyModifiedGaussianCDF`."""

    param_presentations = (
        ParamPresentation(
            "lambda_",
            latex_symbol=r"\lambda",
            meaning=(
                "The rate of the exponential variable added to a standard normal one: a long right tail for a small "
                "value, the normal distribution as it grows."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\normalcdf{\x} - e^{\param{lambda_} (\param{lambda_} / 2 - \x)} \normalcdf{\x - \param{lambda_}}",
        ),
        (r"\tmp{u}", r"\x - \c - \param{r}"),
    )
    expression = r"\fn{F}(\param{r} + \tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The exponentially modified Gaussian CDF, with a Gaussian left tail and a slower, exponential right tail, "
        "shifted down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the sum of a standard normal and an exponential variable of rate $\param{lambda_}$.",
        CDF_DIFFERENCE_NOTE,
        r"Left of 0, where the 2 terms of $\fn{F}$ nearly cancel for a small $\param{lambda_}$, $\fn{F}$ is "
        r"computed from an integral of positive terms over the upper tail of the normal density.",
        OFFSET_FROM_ROOT_NOTE,
        r"The formula uses the rate $\param{lambda_}$, as statistics references do; chromatography uses the time "
        r"constant $1 / \param{lambda_}$.",
        r"The recipes split at the origin $\x - \c = 0$, not at the median, which moves with $\param{lambda_}$.",
        r"The right tail recipe's $|\param{r}|$ ends at $10^{2}$: up to there, the test problems' difficulty still "
        r"rises with $|\param{r}|$.",
    )
    param_conditions = (r"$\param{lambda_} > 0$", *CDF_PARAM_CONDITIONS)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
