"""This formula is the normal CDF minus its value at the root, ``F(x - c) - F(r)``, with ``F`` the standard one."""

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
    offset_from_root,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import normal_cdf_difference, normal_log_normalized_density

from .helpers import SYMMETRIC_DISTRIBUTION_NOTE, WholeLineRecipeTupleCounts, whole_line_recipes


class NormalCDF(Formula):
    """`NormalCDF` is ``F(x - c) - F(r)``, with ``F(y) = erfc(-y/sqrt(2))/2``, the standard normal CDF.

    The category's docstring describes the form and its parameters.
    """

    number = (2, 11, 1, 1)
    name = "Normal CDF"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + u) - F(r)`` with `normal_cdf_difference`, ``u`` the offset of ``x`` from the root."""
        return normal_cdf_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes left of the median; a presentation note gives where the tail recipe ends."""
        return whole_line_recipes(
            tuple_counts_left=WholeLineRecipeTupleCounts(near_linear=150, body=150, tail=150, step=150),
            highest_log10_r_of_tail_left=1.5,
        )

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_distribution_param_tuple_valid(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=normal_log_normalized_density(r),
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        # F(0) - F(-1) = erf(1/sqrt(2))/2
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 1.0, "d2": 1.5}, x=0.0, c=0.0, expected=0.5 * math.erf(math.sqrt(0.5)), rtol=1e-14
        ),
        # F(-29) - F(-30), with x - c = -29, in the left tail
        FormulaTestCase.value(
            params={"r": -30.0, "d1": 0.1, "d2": 0.1},
            x=-28.5,
            c=0.5,
            expected=0.5 * (math.erfc(29.0 * math.sqrt(0.5)) - math.erfc(30.0 * math.sqrt(0.5))),
            rtol=1e-12,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        # the density at the root, exp(-800)/sqrt(2*pi), below 2^-1000
        FormulaTestCase.invalid(params={"r": -40.0, "d1": 0.025, "d2": 0.025}),
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class NormalCDFPresentation(FormulaPresentation, formula=NormalCDF):
    """This class declares what a reader sees of `NormalCDF`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = (
        (r"\fn{F}(\x)", r"\frac{1}{2} \operatorname{erfc}\left(-\frac{\x}{\sqrt{2}}\right)"),
        (r"\tmp{u}", r"\x - \c - \param{r}"),
    )
    expression = r"\fn{F}(\param{r} + \tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = r"The normal CDF, an S-shaped rise from 0 to 1, shifted down by its value at the root."
    notes = (
        r"$\fn{F}$ is the CDF of the standard normal distribution, written with the complementary error function.",
        CDF_DIFFERENCE_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        SYMMETRIC_DISTRIBUTION_NOTE,
        r"The tail recipe's $|\param{r}|$ ends at $10^{1.5}$, because from $|\param{r}| = 10^{1.58}$ on, the "
        r"density at the root falls below $2^{-1000}$.",
    )
    param_conditions = CDF_PARAM_CONDITIONS
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
