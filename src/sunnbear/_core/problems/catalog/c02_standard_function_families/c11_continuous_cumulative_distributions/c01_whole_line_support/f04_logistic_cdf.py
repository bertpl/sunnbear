"""This formula is the logistic CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    interval_around_root,
    is_distribution_param_tuple_valid,
    offset_from_root,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import logistic_cdf_difference, logistic_log_density

from .helpers import SYMMETRIC_DISTRIBUTION_NOTE, WholeLineRecipeTupleCounts, whole_line_recipes


class LogisticCDF(Formula):
    """`LogisticCDF` is ``F(x - c) - F(r)``, with ``F(y) = 1/(1 + e^-y)``, the logistic function.

    The category's docstring describes the form and its parameters.
    """

    number = (2, 11, 1, 4)
    name = "Logistic CDF"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + u) - F(r)`` with `logistic_cdf_difference`, ``u`` the offset of ``x`` from the root."""
        return logistic_cdf_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes left of the median; a presentation note gives where the tail recipe ends."""
        return whole_line_recipes(
            tuple_counts_left=WholeLineRecipeTupleCounts(near_linear=150, body=150, tail=150, step=150),
            highest_log10_r_of_tail_left=2.0,
        )

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`.

        The logistic density needs no normalizing constant, so its log-density is that of the normalized density.
        """
        return is_distribution_param_tuple_valid(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=logistic_log_density(r),
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        # F(0) - F(-ln(3)) = 1/2 - 1/4
        FormulaTestCase.value(
            params={"r": -math.log(3.0), "d1": 1.0, "d2": 1.5}, x=0.5, c=0.5, expected=0.25, rtol=1e-14
        ),
        # F(-29) - F(-30), in the left tail, with x - c = -29
        FormulaTestCase.value(
            params={"r": -30.0, "d1": 0.1, "d2": 0.1},
            x=-28.5,
            c=0.5,
            expected=1.0 / (1.0 + math.exp(29.0)) - 1.0 / (1.0 + math.exp(30.0)),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        # the density at the root, about e^-800, below 2^-1000
        FormulaTestCase.invalid(params={"r": -800.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogisticCDFPresentation(FormulaPresentation, formula=LogisticCDF):
    """This class declares what a reader sees of `LogisticCDF`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = (
        (r"\fn{F}(\x)", r"\frac{1}{1 + e^{-\x}}"),
        (r"\tmp{u}", r"\x - \c - \param{r}"),
    )
    expression = r"\fn{F}(\param{r} + \tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The logistic CDF, an S-shaped rise from 0 to 1 that approaches both exponentially, shifted down by its "
        r"value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the standard logistic distribution, the logistic function.",
        r"Where $|\tmp{u}| \le 1$, the difference is computed as the product "
        r"$\fn{F}(\param{r}) \fn{F}(-\param{r} - \tmp{u}) (e^{\tmp{u}} - 1)$, which keeps full precision next to "
        r"the root.",
        r"Where $|\tmp{u}| > 1$, the difference is that of 2 tail probabilities on the root's side: of $\fn{F}$ "
        r"where $\param{r} \le 0$, and of $1 - \fn{F}$ otherwise.",
        OFFSET_FROM_ROOT_NOTE,
        SYMMETRIC_DISTRIBUTION_NOTE,
        r"The tail recipe's $|\param{r}|$ ends at $10^{2}$: up to there, the test problems' difficulty still rises "
        r"with $|\param{r}|$.",
    )
    param_conditions = CDF_PARAM_CONDITIONS
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
