"""This formula is the Gumbel CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAMS,
    interval_around_root,
    is_distribution_param_tuple_valid,
    offset_from_root,
)
from sunnbear._core.problems.core import EffectOfC, Formula, FormulaPresentation, FormulaTestCase, ParamRecipe
from sunnbear._core.utils.math_functions import gumbel_cdf_difference, gumbel_log_density

from .helpers import WholeLineRecipeTupleCounts, whole_line_recipes


class GumbelCDF(Formula):
    """`GumbelCDF` is ``F(x - c) - F(r)``, with ``F(y) = exp(-e^-y)``, the standard Gumbel CDF.

    The CDF approaches 0 doubly exponentially on the left and 1 exponentially on the right. The category's docstring
    describes the form and its parameters.
    """

    number = (2, 11, 1, 6)
    name = "Gumbel CDF"
    params = ROOT_AND_DISTANCE_PARAMS
    presentation = FormulaPresentation(
        definitions=(
            (r"\fn{F}(\x)", r"e^{-e^{-\x}}"),
            (r"\tmp{u}", r"\x - \c - \param{r}"),
        ),
        expression=r"\fn{F}(\param{r} + \tmp{u}) - \fn{F}(\param{r})",
        interval=INTERVAL_AROUND_ROOT_LATEX,
        summary=(
            r"The Gumbel CDF, a skewed S-shaped rise that leaves 0 doubly exponentially and approaches 1 "
            r"exponentially, shifted down by its value at the root."
        ),
        notes=(
            r"$\fn{F}$ is the CDF of the standard Gumbel distribution.",
            r"The ratio of the 2 values of $\fn{F}$ is $e^{e^{-\param{r}} (1 - e^{-\tmp{u}})}$. Where its exponent "
            r"lies between -1 and 1, the difference is computed as $\fn{F}(\param{r})$ times that ratio minus 1, from "
            r"the exponent with full precision, which keeps full precision next to the root; elsewhere the 2 values "
            r"differ by more than a factor $e$, and they are subtracted.",
            OFFSET_FROM_ROOT_NOTE,
            r"The recipes split at the origin $\x - \c = 0$, the mode, not at the median $-\ln(\ln(2))$.",
            r"The left tail recipe's $|\param{r}|$ ends at $10^{0.8}$, because from $|\param{r}| = 10^{0.82}$ on, the "
            r"density at the root falls below $2^{-1000}$. The right one ends at $10^{2}$: up to there, the test "
            r"problems' difficulty still rises with $|\param{r}|$.",
        ),
        param_conditions=CDF_PARAM_CONDITIONS,
    )
    effect_of_c = EffectOfC.SHIFTS_X

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + u) - F(r)`` with `gumbel_cdf_difference`, ``u`` the offset of ``x`` from the root."""
        return gumbel_cdf_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes on either side of the origin; a presentation note gives where the 2 tail recipes end."""
        return whole_line_recipes(
            tuple_counts_left=WholeLineRecipeTupleCounts(near_linear=150, body=150, tail=150, step=150),
            tuple_counts_right=WholeLineRecipeTupleCounts(near_linear=150, body=150, tail=150, step=150),
            highest_log10_r_of_tail_left=0.8,
            highest_log10_r_of_tail_right=2.0,
            origin_name="the origin",
        )

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`.

        The Gumbel density needs no normalizing constant, so its log-density is that of the normalized density.
        """
        return is_distribution_param_tuple_valid(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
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
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )
