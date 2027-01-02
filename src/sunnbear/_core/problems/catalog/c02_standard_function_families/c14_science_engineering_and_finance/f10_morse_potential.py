"""This formula is the Morse potential minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import (
    c_range_too_narrow_reason,
    offset_from_root_note,
    root_moves_by_c_note,
)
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
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS, offset_from_root

# `_LOWEST_DISTANCE_FROM_MINIMUM` is the smallest distance from the minimum to the root. Closer to the minimum,
# candidate validation finds no range of ``c`` that is wide enough.
_LOWEST_DISTANCE_FROM_MINIMUM = 2.0**-20


class MorsePotentialParamConditions(ParamConditionsEnum):
    """`MorsePotentialParamConditions` holds the conditions on the parameters of `MorsePotential`."""

    ROOT_IS_INSIDE_INTERVAL = r"$\param{a} < \param{r} < \param{b}$, so that the root lies inside the interval"
    ROOT_IS_AWAY_FROM_MINIMUM = (
        r"$|\param{r}| \ge 2^{-20}$, so that the root lies away from the minimum, "
        rf"{c_range_too_narrow_reason()}"
    )
    VALUE_AT_LOWER_BOUND_IS_WITHIN_LIMIT = (
        r"$|f| \le 10^{150}$ at the lower bound, for $\c = 0$, so that $f$ stays far from overflow"
    )
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$2 e^{-\param{r}} \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f$ has opposite signs at the 2 bounds at $\c = 0$, so that the interval doesn't hold a 2nd point at "
        r"which the curve is as high as at the root: a root left of $-\ln(2)$ has no such point, a root between "
        r"$-\ln(2)$ and 0 has it on the tail, and a root right of 0 has it between $-\ln(2)$ and 0"
    )


class MorsePotential(Formula):
    """`MorsePotential` is ``F(x - c) - F(r)`` on ``[a, b]``, with ``F(x) = (1 - exp(-x))^2 - 1``.

    ``F`` is the energy of 2 atoms at a distance from each other, divided by the depth of the energy's minimum. ``x``
    grows linearly with that distance, and is 0 at the distance at which the energy is lowest.

    ``F`` has its minimum, -1, at 0. Left of the minimum, ``F`` is extremely steep: it grows like ``exp(-2*x)``. Right
    of the minimum, it rises toward 0 along a flat tail, as ``-2*exp(-x)``.

    - ``r`` is the root at ``c = 0``, at least 2^-20 from 0. Below 0, the root lies on the steep side, and above 0, on
      the side with the flat tail.

      Right of a root on the tail, ``abs(f)`` is at most about ``2*exp(-r)``. A tuple is valid only when that value is
      at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`, so that f does not underflow to 0 there.
    - ``a`` and ``b`` are the bounds of the interval. At ``a``, ``abs(f)`` is at most `HIGHEST_ABS_FUNCTION_VALUE`,
      which it passes near ``a = -173``.

    For ``r > -log(2)``, the curve has a 2nd point with the root's value, on the other side of the minimum. A tuple is
    valid only when f has opposite signs at the 2 bounds, so that the interval doesn't hold this 2nd point.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    With ``offset = x - c - r``, the formula computes ``F(x - c) - F(r)`` as::

        exp(-r)*expm1(-offset)*(expm1(-(x - c)) + expm1(-r))

    The 2 terms of the sum have the same sign next to the root, so they don't cancel there.

    References:
        - Morse, P. M. (1929). Diatomic Molecules According to the Wave Mechanics. II. Vibrational Levels. Physical
          Review, 34(1), 57-64. https://doi.org/10.1103/PhysRev.34.57
    """

    number = (2, 14, 10)
    name = "Morse potential"
    stable_id = "wqul46ze"
    param_names = ("r", "a", "b")
    param_conditions = (MorsePotentialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, a: float, b: float) -> float:
        """Evaluate ``F(x - c) - F(r)`` as a product that doesn't cancel next to the root."""
        offset = offset_from_root(x, c, r)
        return math.exp(-r) * math.expm1(-offset) * (math.expm1(-(x - c)) + math.expm1(-r))

    def interval_bounds(self, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 2 with the root right of the minimum, and 3 with the root left of it.

        - Right of the minimum, next to it: ``r`` from 2^-20 to 1, with the lower bound at the minimum and the upper
          bound from 1/2 to 2^20.
        - On the tail: ``r`` from 1 to 256, with the lower bound from -1 to 1 and the upper bound from 8 to 2^40. A
          larger ``r`` hardly changes the difficulty.
        - Left of the minimum, next to it: ``r`` from -1/4 to -2^-20, with the lower bound from -256 to -1 and the upper
          bound at the minimum.
        - On the steep side: ``r`` from -64 to -1/2, with the lower bound from -256 to -1 and the upper bound from 0
          to 32.
        - On the steep side, with a long tail: ``r`` from -64 to -1/2, with the lower bound from -256 to -1 and the
          upper bound from 32 to 2^40.

        `check_param_tuple_validity` drops the tuples whose root lies outside the interval, those whose lower bound lies
        so far left that ``F`` is too large, and those whose interval holds the 2nd point at which the curve is as high
        as at the root.
        """
        a_on_steep_side_axis = ParamAxis("a", 0.0, 8.0, 0.25, ParamNotation.NEG_POW2)
        r_on_steep_side_axis = ParamAxis("r", -1.0, 6.0, 0.25, ParamNotation.NEG_POW2)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", 0.0, 0.0, 1.0),
                    ParamAxis("b", -1.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The root lies right of the minimum, up to extremely close to it, where the function is nearly "
                    "flat. The closer, the harder the test problems, except on extremely wide intervals. With a root "
                    "close to the minimum, intervals wider than those of this recipe are easier."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 8.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", -1.0, 1.0, 0.1),
                    ParamAxis("b", 3.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=160,
                summary=(
                    "The root lies on the slow rise right of the minimum, up to extremely far out on the flat tail. "
                    "The further out the root and the wider the interval, the harder the test problems, until the "
                    "difficulty levels off."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -20.0, -2.0, 0.5, ParamNotation.NEG_POW2),
                    a_on_steep_side_axis,
                    ParamAxis("b", 0.0, 0.0, 1.0),
                ),
                n_tuples=100,
                summary=(
                    "The root lies left of the minimum and close to it. The interval starts on the steep side, in some "
                    "test problems extremely far up."
                ),
            ),
            ParamProductGrid(
                axes=(
                    r_on_steep_side_axis,
                    a_on_steep_side_axis,
                    ParamAxis("b", 0.0, 32.0, 0.5),
                ),
                n_tuples=100,
                summary=(
                    "The root lies on the steep side, and the interval ends at the minimum or on the first part of the "
                    "tail. The further the interval reaches up the steep side, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    r_on_steep_side_axis,
                    a_on_steep_side_axis,
                    ParamAxis("b", 5.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=140,
                summary=(
                    "The root lies on the steep side, and the interval also holds the minimum and an extremely long "
                    "flat tail. The longer the tail, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = MorsePotentialParamConditions
        if not a < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)
        elif not abs(r) >= _LOWEST_DISTANCE_FROM_MINIMUM:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_MINIMUM)
        # only the value at the lower bound can be large
        elif not self._has_values_within_limit_at_bounds(r, a, b):
            return ParamTupleValidity.new_invalid(conditions.VALUE_AT_LOWER_BOUND_IS_WITHIN_LIMIT)
        elif not 2.0 * math.exp(-r) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        elif not self._has_opposite_signs_at_bounds(r, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    # F(-log(t)) is t^2 - 2*t: -3/4 at t = 1/2, and 0 at t = 2
    test_cases = (
        FormulaTestCase.value(params={"r": 0.5, "a": 0.0, "b": 8.0}, x=0.5, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 0.5, "a": 0.0, "b": 8.0}, x=0.75, c=0.25, expected=0.0),
        FormulaTestCase.value(params={"r": math.log(2.0), "a": 0.0, "b": 8.0}, x=0.0, c=0.0, expected=-0.25),
        FormulaTestCase.value(params={"r": math.log(2.0), "a": 0.0, "b": 8.0}, x=0.5, c=0.5, expected=-0.25),
        FormulaTestCase.value(params={"r": math.log(2.0), "a": 0.0, "b": 8.0}, x=math.log(4.0), c=0.0, expected=0.3125),
        # far out on the tail, where F is 0 in float64
        FormulaTestCase.value(params={"r": math.log(2.0), "a": 0.0, "b": 2.0**40}, x=2.0**40, c=0.0, expected=0.75),
        # a root on the steep side
        FormulaTestCase.value(params={"r": -math.log(2.0), "a": -2.0, "b": 0.0}, x=0.0, c=0.0, expected=-1.0),
        FormulaTestCase.value(params={"r": -math.log(2.0), "a": -2.0, "b": 0.0}, x=-math.log(4.0), c=0.0, expected=8.0),
        FormulaTestCase.invalid(params={"r": 0.5, "a": 0.5, "b": 8.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 8.0, "a": 0.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"r": 2.0**-21, "a": 0.0, "b": 8.0}),  # the root too close to the minimum
        FormulaTestCase.invalid(params={"r": -(2.0**-21), "a": -8.0, "b": 0.0}),
        FormulaTestCase.invalid(params={"r": -1.0, "a": -173.0, "b": 8.0}),  # F is too large at the lower bound
        FormulaTestCase.invalid(params={"r": 700.0, "a": 0.0, "b": 1024.0}),  # f is too small right of the root
        FormulaTestCase.invalid(params={"r": 1.0, "a": -1.0, "b": 8.0}),  # the 2nd point, near -0.49, in the interval
        FormulaTestCase.invalid(params={"r": -0.5, "a": -1.0, "b": 8.0}),  # the 2nd point, near 1.05, in the interval
        FormulaTestCase.interval_bounds(params={"r": 0.5, "a": -0.25, "b": 8.0}, expected=(-0.25, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class MorsePotentialPresentation(FormulaPresentation, formula=MorsePotential):
    """This class declares what a reader sees of `MorsePotential`."""

    param_presentations = (
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of the root at $\c = 0$. The minimum lies at 0. Below 0, the root lies on the steep "
                "side, and above 0, on the side with the flat tail."
            ),
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\fn{F}(\x)", r"\left(1 - e^{-\x}\right)^2 - 1"),)
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The Morse potential, which is the energy of 2 atoms as a function of the distance between them, minus its "
        "value at the root. It falls extremely steeply to its minimum, and then rises along a flat tail."
    )
    notes = (
        r"The energy of 2 atoms at the distance $R$ is usually written as $$D \left(1 - e^{-\alpha (R - "
        r"R_0)}\right)^2 - D.$$ Here, the energy's minimum is called the well: $D$ is the well's depth; $\alpha$ sets "
        r"the well's width; and $R_0$ is the equilibrium distance, at which the energy is lowest.",
        r"$\fn{F}(\x)$ is the energy divided by $D$, at $\x = \alpha (R - R_0)$.",
        root_moves_by_c_note(r"\param{r}"),
        r"$\fn{F}$ has its minimum, $-1$, at 0. For $\param{r} > -\ln(2)$, the curve has a 2nd point with the root's "
        r"value, at $-\ln(2 - e^{-\param{r}})$ for $\c = 0$, on the other side of the minimum.",
        offset_from_root_note(r"\param{r}"),
        r"$f$ is computed as $$e^{-\param{r}} \operatorname{expm1}(-\Delta) \left(\operatorname{expm1}(-(\x - \c)) + "
        r"\operatorname{expm1}(-\param{r})\right),$$ where $\operatorname{expm1}(z)$ is $e^z - 1$, computed without "
        r"cancellation for a small $z$. Next to the root, the 2 terms of the sum have the same sign, so they don't "
        r"cancel.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
