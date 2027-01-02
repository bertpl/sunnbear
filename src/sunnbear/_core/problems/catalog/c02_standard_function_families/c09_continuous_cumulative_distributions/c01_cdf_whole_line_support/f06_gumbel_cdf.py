"""This formula is the Gumbel CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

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
from sunnbear._core.utils.math_functions import gumbel_cdf_difference, gumbel_log_density, offset_from_root

from .helpers import WholeLineRecipeTupleCounts, WholeLineSideSpec, whole_line_recipes


class GumbelCDF(Formula):
    """`GumbelCDF` is ``F(x - c) - F(r)``, with ``F(u) = exp(-e^-u)``, the standard Gumbel CDF.

    The category's docstring describes the form and its parameters.
    """

    number = (2, 9, 1, 6)
    name = "Gumbel CDF"
    stable_id = "qhhmhj0n"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES
    param_conditions = (CDFParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(x - c) - F(r)`` with `gumbel_cdf_difference`."""
        return gumbel_cdf_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes on each side of the origin; a presentation note gives where the 2 tail recipes end."""
        return whole_line_recipes(
            left=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=75, body=50, tail=80, step=75),
                highest_log10_r_of_tail=0.8,
            ),
            right=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=150, body=50, tail=80, step=75),
                highest_log10_r_of_tail=2.0,
            ),
            origin_name="the origin",
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`.

        The Gumbel density needs no normalizing constant, so its log-density is that of the normalized density.
        """
        return check_distribution_param_tuple_validity(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            is_cdf=True,
            log_density_at_root=gumbel_log_density(r),
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        # F(0) - F(-ln(2)) = e^-1 - e^-2
        FormulaTestCase.value(
            params={"r": -math.log(2.0), "d1": 1.0, "d2": 1.5},
            x=0.5,
            c=0.5,
            expected=math.exp(-1.0) - math.exp(-2.0),
            rtol=1e-14,
        ),
        # F(31) - F(30), in the right tail, where both values lie within 1e-13 of 1: e^-e^-31 - e^-e^-30
        FormulaTestCase.value(
            params={"r": 30.0, "d1": 0.1, "d2": 0.1},
            x=31.5,
            c=0.5,
            expected=-math.expm1(-math.exp(-31.0)) + math.expm1(-math.exp(-30.0)),
            rtol=1e-12,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        # the density at the root, exp(7 - e^7), below 2^-1000
        FormulaTestCase.invalid(params={"r": -7.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"r": -1.5, "d1": 1e-20, "d2": 0.5}),  # the lower bound rounds to the root
        # f is about -2*10^-304 at the lower bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"r": -6.55, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GumbelCDFPresentation(FormulaPresentation, formula=GumbelCDF):
    """This class declares what a reader sees of `GumbelCDF`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = ((r"\fn{F}(\x)", r"e^{-e^{-\x}}"),)
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The Gumbel CDF, skewed, with a doubly exponential left tail and an exponential right tail, shifted down by "
        "its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the standard Gumbel distribution.",
        ROOT_MOVES_BY_C_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        r"The ratio of the 2 values of $\fn{F}$ is $e^{z}$, with $z = e^{-\param{r}} (1 - e^{-\Delta})$. Where $z$ "
        r"lies between -1 and 1, the difference is computed as $\fn{F}(\param{r}) (e^{z} - 1)$, with $e^{z} - 1$ taken "
        r"directly from $z$, which keeps full precision next to the root.",
        r"Where $z$ lies outside $[-1, 1]$, the 2 values of $\fn{F}$ differ by more than a factor $e$, and they are "
        r"subtracted.",
        r"The recipes split at the origin $\x - \c = 0$, the mode, not at the median $-\ln(\ln(2))$.",
        r"The left tail recipe's $|\param{r}|$ ends at $10^{0.8}$, because from $|\param{r}| = 10^{0.82}$ on, the "
        r"density at the root falls below $2^{-1000}$. The right one ends at $10^{2}$: up to there, the test problems' "
        r"difficulty still rises with $|\param{r}|$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
