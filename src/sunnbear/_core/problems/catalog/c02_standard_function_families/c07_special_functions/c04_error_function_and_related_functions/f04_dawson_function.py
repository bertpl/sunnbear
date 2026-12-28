"""This formula is the Dawson function minus its value at the root, ``D(x - c) - D(r)``."""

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
from sunnbear._core.utils.math_functions import dawson_function, dawson_function_difference, offset_from_root

# The maximum of D lies where its derivative 1 - 2*x*D(x) is 0; mpmath's `findroot` gave this x at 40 digits.
_X_OF_MAXIMUM = 0.9241388730045917


class DawsonFunctionParamConditions(ParamConditionsEnum):
    """`DawsonFunctionParamConditions` holds the conditions on the parameters of `DawsonFunction`."""

    R_AND_DISTANCES_ARE_IN_RANGE = r"$\param{r} \ge 0$, $\param{d1} > 0$ and $\param{d2} > 0$"
    ROOT_UP_TO_MAXIMUM_IS_ONLY_ROOT = (
        r"for $\param{r}$ up to the maximum of $\fn{D}$, $\fn{D}$ is above $\fn{D}(\param{r})$ at the upper bound, so "
        "that the interval holds 1 root"
    )
    ROOT_BEYOND_MAXIMUM_IS_ONLY_ROOT = (
        r"for $\param{r}$ beyond the maximum of $\fn{D}$, $\fn{D}$ is above $\fn{D}(\param{r})$ at the lower bound, so "
        "that the interval holds 1 root"
    )


class DawsonFunction(Formula):
    """`DawsonFunction` is ``D(x - c) - D(r)`` on the interval ``[r - d1, r + d2]``.

    ``D(x)`` is ``exp(-x^2)`` times the integral of ``exp(t^2)`` over ``t`` from 0 to ``x``. It is odd. On ``x > 0`` it
    rises from 0 to its maximum, 0.5410 at ``x = 0.9241``, and then slowly decays toward 0, about as ``1/(2*x)``.

    - ``r`` is the root at ``c = 0``; it lies at 0, between 0 and the maximum, or right of the maximum.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    A tuple is valid only when ``D`` crosses the level ``D(r)`` nowhere else on the interval, so that the interval holds
    1 root at ``c = 0``.

    For ``r > 0``, ``D`` crosses the level once on each side of its maximum, and the interval must not reach the
    crossing on the other side from ``r``. So ``D`` must be above the level at the upper bound when ``r`` lies left of
    the maximum, and at the lower bound when ``r`` lies right of it.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``D(r + offset) - D(r)`` with `dawson_function_difference`, where ``offset = x - c - r``; next
    to the root, `dawson_function_difference` sums the Taylor series of ``D`` about ``r``, so that the difference does
    not cancel, also on the slow decay.

    References:
        - NIST Digital Library of Mathematical Functions, §7.2(ii) for the definition of Dawson's integral, which it
          writes as ``F(x)``. https://dlmf.nist.gov/7.2
    """

    number = (2, 7, 4, 4)
    name = "Dawson function"
    stable_id = "dxtce9el"
    param_names = ("r", "d1", "d2")
    param_conditions = (DawsonFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``D(r + offset) - D(r)`` at ``offset = x - c - r``."""
        return dawson_function_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the zero, and the roots left and right of the maximum.

        - The zero: ``r = 0``, with both bounds at a distance of 1/4 to 1024 from the root. On the widest intervals, the
          rise around the root is a tiny part of the interval.
        - Left of the maximum: ``r`` from 0.2 to 0.8. The upper bound lies 0.2 from the root, so it is at most 1, just
          past the maximum, and the lower bound lies up to 1024 from the root.
        - On the decay: ``r`` from 2 to 64, with the lower bound at most 1 from the root, so that it stays right of the
          maximum, and the upper bound up to 4096 from the root.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -2.0, 10.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 10.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=44,
                summary=(
                    "The root is the function's zero, between its minimum and its maximum. Test problems get harder as "
                    "the interval reaches further along the slow decay on either side."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.2, 0.8, 0.2),
                    ParamAxis("d1", -2.0, 10.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d2", 0.2, 0.2, 1.0),
                ),
                summary=(
                    "The root lies on the rise to the maximum, close to the upper bound. Test problems get harder as "
                    "the interval reaches further left."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", 1.0, 6.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -3.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 12.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The root lies right of the maximum, where the function slowly decays toward 0. Test problems get "
                    "harder as the interval reaches further right."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DawsonFunctionParamConditions
        if not (r >= 0.0 and d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.R_AND_DISTANCES_ARE_IN_RANGE)

        lower, upper = self.interval_bounds(r, d1, d2)
        if r <= _X_OF_MAXIMUM and dawson_function(upper) <= dawson_function(r):
            return ParamTupleValidity.new_invalid(conditions.ROOT_UP_TO_MAXIMUM_IS_ONLY_ROOT)
        elif r > _X_OF_MAXIMUM and dawson_function(lower) <= dawson_function(r):
            return ParamTupleValidity.new_invalid(conditions.ROOT_BEYOND_MAXIMUM_IS_ONLY_ROOT)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 2.0, "d1": 1.0, "d2": 4.0}, x=2.5, c=0.5, expected=0.0),
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=0.5380795069127684),
        FormulaTestCase.value(params={"r": 2.0, "d1": 1.0, "d2": 4.0}, x=5.0, c=0.0, expected=-0.19920631449951512),
        FormulaTestCase.value(params={"r": 16.0, "d1": 1.0, "d2": 64.0}, x=64.0, c=0.0, expected=-0.023497942301408895),
        FormulaTestCase.invalid(params={"r": 0.5, "d1": 0.0, "d2": 0.25}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 0.5, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"r": -0.5, "d1": 1.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"r": 0.5, "d1": 1.0, "d2": 4.0}),  # the decay crosses the level
        FormulaTestCase.invalid(params={"r": 2.0, "d1": 2.5, "d2": 4.0}),  # the rise crosses the level
        FormulaTestCase.interval_bounds(params={"r": 2.0, "d1": 1.0, "d2": 4.0}, expected=(1.0, 6.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DawsonFunctionPresentation(FormulaPresentation, formula=DawsonFunction):
    """This class declares what a reader sees of `DawsonFunction`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = ((r"\fn{D}(\x)", r"e^{-\x^2} \int_0^{\x} e^{t^2} \, dt"),)
    expression = r"\fn{D}(\x - \c) - \fn{D}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The Dawson function minus a level, with 1 root: at its zero, on the rise to its maximum, or beyond the "
        "maximum, where the function decays as slowly as the reciprocal of x."
    )
    notes = (
        r"$\fn{D}$ is the Dawson function. It is odd, with its maximum, 0.5410, at $\x = 0.9241$, and decays about as "
        r"$\frac{1}{2 \x}$ for a large $\x$.",
        root_moves_by_c_note(r"\param{r}"),
        offset_from_root_note(r"\param{r}"),
        r"Next to the root, the formula sums the Taylor series of $\fn{D}$ about $\param{r}$ without its constant term "
        r"$\fn{D}(\param{r})$, so that it keeps full precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
