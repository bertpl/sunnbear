"""This formula is the Laplace CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    interval_around_root,
    is_distribution_param_tuple_valid,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import laplace_cdf_difference, laplace_log_normalized_density, offset_from_root

from .helpers import SYMMETRIC_DISTRIBUTION_NOTE, WholeLineRecipeTupleCounts, WholeLineSideSpec, whole_line_recipes


class LaplaceCDF(Formula):
    """`LaplaceCDF` is ``F(x - c) - F(r)``, with ``F`` the standard Laplace CDF.

    ``F(y)`` is ``e^y/2`` for ``y <= 0``, and ``1 - e^-y/2`` above.

    The category's docstring describes the form and its parameters.
    """

    number = (2, 11, 1, 5)
    name = "Laplace CDF"
    stable_id = "ex0kphru"
    param_names = ROOT_AND_DISTANCE_PARAM_NAMES

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + u) - F(r)`` with `laplace_cdf_difference`, ``u`` the offset of ``x`` from the root."""
        return laplace_cdf_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes left of the median; a presentation note gives where the tail recipe ends."""
        return whole_line_recipes(
            left=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=75, body=50, tail=75, step=75),
                highest_log10_r_of_tail=2.0,
            ),
        )

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_distribution_param_tuple_valid(
            self._compiled_formula(),
            (r, d1, d2),
            interval=self.interval_bounds(r, d1, d2),
            log_density_at_root=laplace_log_normalized_density(r),
        )

    test_cases = (
        FormulaTestCase.value(params={"r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),  # the root
        # F(1) - F(-1) = 1 - e^-1, across the median, with x - c = 1
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 1.0, "d2": 2.5}, x=1.5, c=0.5, expected=-math.expm1(-1.0), rtol=1e-14
        ),
        # F(-0.5) - F(-1) = (e^-0.5 - e^-1)/2, left of the median
        FormulaTestCase.value(
            params={"r": -1.0, "d1": 1.0, "d2": 1.5},
            x=-0.5,
            c=0.0,
            expected=0.5 * (math.exp(-0.5) - math.exp(-1.0)),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        # the density at the root, e^-700/2, below 2^-1000
        FormulaTestCase.invalid(params={"r": -700.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LaplaceCDFPresentation(FormulaPresentation, formula=LaplaceCDF):
    """This class declares what a reader sees of `LaplaceCDF`."""

    param_presentations = ROOT_AND_DISTANCE_PARAM_PRESENTATIONS
    definitions = (
        (r"\fn{F}(\x)", r"\begin{cases} e^{\x} / 2 & \x \le 0 \\ 1 - e^{-\x} / 2 & \x > 0 \end{cases}"),
        (r"\tmp{u}", r"\x - \c - \param{r}"),
    )
    expression = r"\fn{F}(\param{r} + \tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The Laplace CDF, 2 exponential pieces that meet at the median, where the second derivative jumps, shifted "
        "down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the standard Laplace distribution.",
        r"Where $\param{r}$ and $\param{r} + \tmp{u}$ lie on the same side of 0, the difference is computed as "
        r"$e^{\param{r}} (e^{\tmp{u}} - 1) / 2$, or its mirror image right of 0, which keeps full precision next "
        r"to the root.",
        r"Where $\param{r}$ and $\param{r} + \tmp{u}$ lie on either side of 0, the difference is the sum of the 2 "
        r"parts on either side of 0.",
        OFFSET_FROM_ROOT_NOTE,
        SYMMETRIC_DISTRIBUTION_NOTE,
        r"The tail recipe's $|\param{r}|$ ends at $10^{2}$: up to there, the test problems' difficulty still rises "
        r"with $|\param{r}|$.",
    )
    param_conditions = CDF_PARAM_CONDITIONS
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
