"""This formula is the Fresnel integral C minus its value at the root, ``C(x - c) - C(r)``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import fresnel_integral_c, fresnel_integral_c_difference, offset_from_root

from .helpers import is_fresnel_integral_level_crossed_only_at_r

# The extrema of C lie where its derivative cos(pi*x^2/2) is 0, at the square roots of the odd integers.
_X_OF_FIRST_MAXIMUM = 1.0
_X_OF_FIRST_MINIMUM = math.sqrt(3.0)
_X_OF_SECOND_MAXIMUM = math.sqrt(5.0)


class FresnelIntegralCParamConditions(ParamConditionsEnum):
    """`FresnelIntegralCParamConditions` holds the conditions on the parameters of `FresnelIntegralC`."""

    R_AND_DISTANCES_ARE_IN_RANGE = r"$0 \le \param{r} < \sqrt{3}$, $\param{d1} > 0$ and $\param{d2} > 0$"
    ROOT_UP_TO_FIRST_MAXIMUM_IS_ONLY_ROOT = (
        r"for $\param{r} \le 1$, either $\fn{C}(\param{r}) < \fn{C}(\sqrt{3})$, or the upper bound is at most "
        r"$\sqrt{3}$ and $\fn{C}$ is above $\fn{C}(\param{r})$ at the upper bound, so that the interval holds 1 root"
    )
    ROOT_BEYOND_FIRST_MAXIMUM_IS_ONLY_ROOT = (
        r"for $\param{r} > 1$, $\fn{C}$ is above $\fn{C}(\param{r})$ at the lower bound, and either "
        r"$\fn{C}(\param{r}) > \fn{C}(\sqrt{5})$ or the upper bound is at most $\sqrt{3}$, so that the interval holds "
        "1 root"
    )


class FresnelIntegralC(Formula):
    """`FresnelIntegralC` is ``C(x - c) - C(r)`` on the interval ``[r - d1, r + d2]``.

    ``C(x)`` is the integral of ``cos(pi*t^2/2)`` over ``t`` from 0 to ``x``. It is odd, and rises from 0 to its first
    and highest maximum, 0.7799 at ``x = 1``.

    ``C`` then oscillates about its limit 1/2, with ripples that shrink as ``x`` grows: their height is about
    ``1/(pi*x)``, and their width about ``1/x``. The first and lowest minimum of ``C`` is 0.3211 at ``x = sqrt(3)``.

    - ``r`` is the root at ``c = 0``; it lies between 0 and the first maximum, or between the first maximum and the
      first minimum.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    A tuple is valid only when ``C`` crosses the level ``C(r)`` nowhere else on the interval, so that the interval holds
    1 root at ``c = 0``; `is_fresnel_integral_level_crossed_only_at_r` checks this condition.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``C(r + offset) - C(r)`` with `fresnel_integral_c_difference`, where ``offset = x - c - r``;
    next to the root, `fresnel_integral_c_difference` sums the Taylor series of ``C`` about ``r``, so that the
    difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §7.2(iii) for the definition. https://dlmf.nist.gov/7.2
    """

    number = (2, 7, 4, 1)
    name = "Fresnel integral C"
    stable_id = "xds71yrd"
    param_names = ("r", "d1", "d2")
    param_conditions = (FresnelIntegralCParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``C(r + offset) - C(r)`` at ``offset = x - c - r``."""
        return fresnel_integral_c_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the rise around 0, and the roots left and right of the first maximum.

        - The rise: ``r`` from 0 to 0.3. Above 0.322, where ``C(r)`` equals the first minimum of ``C``, ``C`` falls back
          to the level ``C(r)`` right of the root. Both bounds lie at a distance of 1/16 to 64 from the root.
        - Left of the first maximum: ``r`` from 0.4 to 0.9, with the upper bound at 0.1 from the root, at or before the
          maximum, and the lower bound up to 64 from the root.
        - Right of the first maximum: ``r`` from 1.1 to 1.25. Above 1.297, where ``C(r)`` equals the second maximum of
          ``C``, ``C`` rises back to the level ``C(r)`` right of the root. The lower bound lies at or after the first
          maximum, and the upper bound up to 64 from the root.

        No recipe puts the root right of the first minimum: such test problems resemble those of the Bessel function of
        the 1st kind.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.3, 0.05),
                    ParamAxis("d1", -4.0, 6.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -4.0, 6.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The root lies on the function's rise around 0. Test problems get harder as the interval reaches "
                    "further into the ripples on either side."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.4, 0.9, 0.1),
                    ParamAxis("d1", -3.0, 6.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", 0.1, 0.1, 1.0),
                ),
                summary=(
                    "The root lies between the central rise and the first maximum, close to the upper bound. Test "
                    "problems get harder as the interval reaches further left."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 1.1, 1.25, 0.01),
                    ParamAxis("d1", 0.05, 0.1, 0.01),
                    ParamAxis("d2", -4.0, 6.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=90,
                summary=(
                    "The root lies just right of the first maximum, close to the lower bound. Test problems get harder "
                    "as the interval reaches further into the ripples on the right."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = FresnelIntegralCParamConditions
        if not (0.0 <= r < _X_OF_FIRST_MINIMUM and d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.R_AND_DISTANCES_ARE_IN_RANGE)

        lower, upper = self.interval_bounds(r, d1, d2)
        is_level_crossed_only_at_r = is_fresnel_integral_level_crossed_only_at_r(
            fresnel_integral_c,
            r,
            lower,
            upper,
            x_of_first_maximum=_X_OF_FIRST_MAXIMUM,
            x_of_first_minimum=_X_OF_FIRST_MINIMUM,
            x_of_second_maximum=_X_OF_SECOND_MAXIMUM,
        )
        if r <= _X_OF_FIRST_MAXIMUM and not is_level_crossed_only_at_r:
            return ParamTupleValidity.new_invalid(conditions.ROOT_UP_TO_FIRST_MAXIMUM_IS_ONLY_ROOT)
        elif not is_level_crossed_only_at_r:
            return ParamTupleValidity.new_invalid(conditions.ROOT_BEYOND_FIRST_MAXIMUM_IS_ONLY_ROOT)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"r": 0.25, "d1": 1.0, "d2": 4.0}, x=0.25, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 0.25, "d1": 1.0, "d2": 4.0}, x=0.75, c=0.5, expected=0.0),
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=0.7798934003768229),
        FormulaTestCase.value(params={"r": 0.25, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=0.5301342500202797),
        FormulaTestCase.value(params={"r": 1.25, "d1": 0.125, "d2": 4.0}, x=1.5, c=0.0, expected=-0.23482956503563354),
        FormulaTestCase.invalid(params={"r": 0.25, "d1": 0.0, "d2": 1.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 0.25, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"r": -0.25, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"r": 0.5, "d1": 1.0, "d2": 4.0}),  # the ripples cross the level
        FormulaTestCase.invalid(params={"r": 0.75, "d1": 1.0, "d2": 0.75}),  # the fall crosses the level
        FormulaTestCase.invalid(params={"r": 1.25, "d1": 1.0, "d2": 1.0}),  # the rise crosses the level
        FormulaTestCase.invalid(params={"r": 1.5, "d1": 0.125, "d2": 4.0}),  # the ripples cross the level
        FormulaTestCase.invalid(params={"r": 2.0, "d1": 0.125, "d2": 0.125}),  # past the first minimum
        FormulaTestCase.interval_bounds(params={"r": 0.25, "d1": 1.0, "d2": 4.0}, expected=(-0.75, 4.25)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class FresnelIntegralCPresentation(FormulaPresentation, formula=FresnelIntegralC):
    """This class declares what a reader sees of `FresnelIntegralC`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = ((r"\fn{C}(\x)", r"\int_0^{\x} \cos\left(\frac{\pi t^2}{2}\right) \, dt"),)
    expression = r"\fn{C}(\x - \c) - \fn{C}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The Fresnel integral C minus a level, with 1 root: on the steep rise through 0, or on either side of the "
        "first maximum. Away from the rise, the function has ripples that get lower and narrower."
    )
    notes = (
        r"$\fn{C}$ is a Fresnel integral. It is odd, and for a large $\x$ it oscillates about its limit $\frac{1}{2}$. "
        r"Its maxima on $\x > 0$ lie at $\x = 1, \sqrt{5}, \sqrt{9}, \ldots$, and its minima at $\x = \sqrt{3}, "
        r"\sqrt{7}, \sqrt{11}, \ldots$",
        root_moves_by_c_note(r"\param{r}"),
        offset_from_root_note(r"\param{r}"),
        r"Next to the root, the formula sums the Taylor series of $\fn{C}$ about $\param{r}$ without its constant term "
        r"$\fn{C}(\param{r})$, so that it keeps full precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
