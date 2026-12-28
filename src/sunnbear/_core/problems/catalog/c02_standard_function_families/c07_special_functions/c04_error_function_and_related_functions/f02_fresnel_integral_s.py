"""This formula is the Fresnel integral S minus its value at the root, ``S(x - c) - S(r)``."""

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
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import fresnel_integral_s, fresnel_integral_s_difference, offset_from_root

from .helpers import is_fresnel_integral_level_crossed_only_at_r

# The extrema of S lie where its derivative sin(pi*x^2/2) is 0, at the square roots of the even integers; at 0, S has
# a triple zero, not an extremum.
_X_OF_FIRST_MAXIMUM = math.sqrt(2.0)
_X_OF_FIRST_MINIMUM = 2.0
_X_OF_SECOND_MAXIMUM = math.sqrt(6.0)


class FresnelIntegralSParamConditions(ParamConditionsEnum):
    """`FresnelIntegralSParamConditions` holds the conditions on the parameters of `FresnelIntegralS`."""

    R_AND_DISTANCES_ARE_IN_RANGE = r"$0 \le \param{r} < 2$, $\param{d1} > 0$ and $\param{d2} > 0$"
    ROOT_UP_TO_FIRST_MAXIMUM_IS_ONLY_ROOT = (
        r"for $\param{r} \le \sqrt{2}$, either $\fn{S}(\param{r}) < \fn{S}(2)$, or the upper bound is at most 2 and "
        r"$\fn{S}$ is above $\fn{S}(\param{r})$ at the upper bound, so that the interval holds 1 root"
    )
    ROOT_BEYOND_FIRST_MAXIMUM_IS_ONLY_ROOT = (
        r"for $\param{r} > \sqrt{2}$, $\fn{S}$ is above $\fn{S}(\param{r})$ at the lower bound, and either "
        r"$\fn{S}(\param{r}) > \fn{S}(\sqrt{6})$ or the upper bound is at most 2, so that the interval holds 1 root"
    )


class FresnelIntegralS(Formula):
    """`FresnelIntegralS` is ``S(x - c) - S(r)`` on the interval ``[r - d1, r + d2]``.

    ``S(x)`` is the integral of ``sin(pi*t^2/2)`` over ``t`` from 0 to ``x``. It is odd, with a triple zero at 0, next
    to which it is about ``pi*x^3/6``. It rises to its first and highest maximum, 0.7140 at ``x = sqrt(2)``.

    ``S`` then oscillates about its limit 1/2, with ripples that shrink as ``x`` grows: their height is about
    ``1/(pi*x)``, and their width about ``1/x``. The first and lowest minimum of ``S`` is 0.3434 at ``x = 2``.

    - ``r`` is the root at ``c = 0``; it lies at the triple zero, between the triple zero and the first maximum, or
      between the first maximum and the first minimum.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    A tuple is valid only when ``S`` crosses the level ``S(r)`` nowhere else on the interval, so that the interval holds
    1 root at ``c = 0``; `is_fresnel_integral_level_crossed_only_at_r` checks this condition.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``S(r + offset) - S(r)`` with `fresnel_integral_s_difference`, where ``offset = x - c - r``;
    next to the root, `fresnel_integral_s_difference` sums the Taylor series of ``S`` about ``r``, so that the
    difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §7.2(iii) for the definition. https://dlmf.nist.gov/7.2
    """

    number = (2, 7, 4, 2)
    name = "Fresnel integral S"
    stable_id = "qzawa2wo"
    param_names = ("r", "d1", "d2")
    param_conditions = (FresnelIntegralSParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``S(r + offset) - S(r)`` at ``offset = x - c - r``."""
        return fresnel_integral_s_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: the triple zero, the rise next to it, and the roots left and right of the first maximum.

        - The triple zero: ``r = 0``, with few test problems, because they hardly differ from each other.
        - Next to the triple zero: ``r`` from 2^-30 to 1/2. Above 0.904, where ``S(r)`` equals the first minimum of
          ``S``, ``S`` falls back to the level ``S(r)`` right of the root. The slope at the root shrinks as ``r^2``, so
          the empirical difficulty index (EDI) rises gradually as ``r`` falls, until it is close to the EDI at the
          triple zero.
        - Left of the first maximum: ``r`` from 0.9 to 1.3, with the upper bound at 0.1 from the root, before the
          maximum, and the lower bound up to 64 from the root.
        - Right of the first maximum: ``r`` from 1.5 to 1.6. Above 1.613, where ``S(r)`` equals the second maximum of
          ``S``, ``S`` rises back to the level ``S(r)`` right of the root. The lower bound lies next to the first
          maximum, and the upper bound up to 64 from the root.

        No recipe puts the root right of the first minimum: such test problems resemble those of the Bessel function of
        the 1st kind.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -2.0, 6.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 6.0, 2.0, ParamNotation.POW2),
                ),
                summary="The root is the function's triple zero, where the function is very flat.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -30.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", -4.0, 6.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -4.0, 6.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The root lies right of the triple zero, from extremely close to it to well up the rise. The "
                    "closer to the triple zero, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.9, 1.3, 0.1),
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
                    ParamAxis("r", 1.5, 1.6, 0.05),
                    ParamAxis("d1", 0.1, 0.1, 1.0),
                    ParamAxis("d2", -4.0, 6.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    "The root lies just right of the first maximum, close to the lower bound. Test problems get harder "
                    "as the interval reaches further into the ripples on the right."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = FresnelIntegralSParamConditions
        if not (0.0 <= r < _X_OF_FIRST_MINIMUM and d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.R_AND_DISTANCES_ARE_IN_RANGE)

        lower, upper = self.interval_bounds(r, d1, d2)
        is_level_crossed_only_at_r = is_fresnel_integral_level_crossed_only_at_r(
            fresnel_integral_s,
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
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 0.25, "d1": 1.0, "d2": 4.0}, x=0.75, c=0.5, expected=0.0),
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=0.43825914739035476),
        FormulaTestCase.value(params={"r": 0.25, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=0.43008354715457703),
        FormulaTestCase.value(params={"r": 1.5, "d1": 0.0625, "d2": 4.0}, x=1.625, c=0.0, expected=-0.0788339914141004),
        FormulaTestCase.invalid(params={"r": 0.25, "d1": 0.0, "d2": 1.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 0.25, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"r": -0.25, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"r": 1.0, "d1": 1.0, "d2": 4.0}),  # the ripples cross the level
        FormulaTestCase.invalid(params={"r": 1.25, "d1": 1.0, "d2": 0.5}),  # the fall crosses the level
        FormulaTestCase.invalid(params={"r": 1.5, "d1": 1.0, "d2": 1.0}),  # the rise crosses the level
        FormulaTestCase.invalid(params={"r": 1.75, "d1": 0.125, "d2": 4.0}),  # the ripples cross the level
        FormulaTestCase.invalid(params={"r": 2.25, "d1": 0.125, "d2": 0.125}),  # past the first minimum
        FormulaTestCase.interval_bounds(params={"r": 0.25, "d1": 1.0, "d2": 4.0}, expected=(-0.75, 4.25)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class FresnelIntegralSPresentation(FormulaPresentation, formula=FresnelIntegralS):
    """This class declares what a reader sees of `FresnelIntegralS`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = ((r"\fn{S}(\x)", r"\int_0^{\x} \sin\left(\frac{\pi t^2}{2}\right) \, dt"),)
    expression = r"\fn{S}(\x - \c) - \fn{S}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The Fresnel integral S minus a level, with 1 root: at or next to its triple zero, or on either side of the "
        "first maximum. Away from the triple zero, the function has ripples that get lower and narrower."
    )
    notes = (
        r"$\fn{S}$ is a Fresnel integral. It is odd, with a triple zero at $\x = 0$, and for a large $\x$ it "
        r"oscillates about its limit $\frac{1}{2}$. Its maxima on $\x > 0$ lie at $\x = \sqrt{2}, \sqrt{6}, \sqrt{10}, "
        r"\ldots$, and its minima at $\x = \sqrt{4}, \sqrt{8}, \sqrt{12}, \ldots$",
        root_moves_by_c_note(r"\param{r}"),
        offset_from_root_note(r"\param{r}"),
        r"Next to the root, the formula sums the Taylor series of $\fn{S}$ about $\param{r}$ without its constant term "
        r"$\fn{S}(\param{r})$, so that it keeps full precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
