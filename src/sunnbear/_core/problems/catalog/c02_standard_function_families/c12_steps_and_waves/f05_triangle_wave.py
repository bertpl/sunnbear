"""This formula is the triangle wave minus a level, ``tri(x - c) - d``, with a root on each line between 2 kinks."""

import math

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


class TriangleWaveParamConditions(ParamConditionsEnum):
    """`TriangleWaveParamConditions` holds the conditions on the parameters of `TriangleWave`."""

    D_IS_BETWEEN_MINUS_1_AND_1 = r"$-1 < \param{d} < 1$"
    B_IS_POSITIVE = r"$\param{b} > 0$"
    WAVE_LIES_BELOW_LEVEL_AT_UPPER_BOUND = (
        r"the triangle wave lies below $\param{d}$ at $\param{b}$, so that the function changes sign on the interval"
    )


class TriangleWave(Formula):
    """`TriangleWave` is ``tri(x - c) - d`` on ``[0, b]``, with the triangle wave ``tri``.

    ``tri(u) = 1 - 4*abs(u/2 - floor(u/2 + 1/2))`` has period 2: it falls in a line from 1 at each even integer to -1 at
    the next odd integer, and rises in a line back to 1. It has a kink at each integer.

    Each line between 2 kinks crosses the level ``d`` once, so it holds 1 root of the function.

    - ``d`` is the level, between -1 and 1: it sets how far the roots lie from the kinks.
    - ``b`` is the upper bound of the interval: any value above 0 at which the wave lies below the level at ``c = 0``.
      The wave then starts at a maximum, above the level, and ends below the level, so the function changes sign on the
      interval and has an odd number of roots there.

    Once an interpolating solver has narrowed its interval to a part of 1 line, it finds the root in a few evaluations.

    ``c`` shifts x. The shift is ``c`` itself, not ``c`` scaled by ``b``, because the distance from a bound to the
    nearest root, which sets the c-range, is below 1 at every ``b``.
    """

    number = (2, 12, 5)
    name = "Triangle wave"
    stable_id = "qe9q30s5"
    param_names = ("d", "b")
    param_conditions = (TriangleWaveParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, b: float) -> float:
        """Evaluate ``tri(x - c) - d`` as ``(1 - d) - 4*abs(u/2 - floor(u/2 + 1/2))``, with ``u = x - c``.

        Subtracting ``d`` last would round the wave to the spacing of the floats near ``d``. For a level close to 1,
        the 1st root lies near 0, where the floats lie closer together than near ``d``, so f would be exactly 0 on
        several floats around that root.
        """
        half_u = 0.5 * (x - c)
        return (1.0 - d) - 4.0 * abs(half_u - math.floor(half_u + 0.5))

    def interval_bounds(self, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: all pairs ``(d, b)`` with ``b`` below 2, and a subset of the pairs with ``b`` up to 2^30.

        In both, `check_param_tuple_validity` drops the pairs whose wave lies at or above the level at ``b``.

        - The pairs with ``b`` below 2: the interval holds 1 root, on the line before its kink at 1. At a few pairs, the
          wave equals the level at ``b`` except for a rounding error, so a 2nd root lies almost on the upper bound. A
          small negative ``c`` moves that root into the interval, and the function then has the same sign at both
          bounds. These pairs have no c-range, so validation rejects them.
        - The subset: ``b`` ends at the round value 2^30. At the levels -1/2, 0 and 1/2, the roots are exactly
          representable as floats. For many values of ``b`` above 2^30, a bisection midpoint then lands exactly on a
          root in a few of the benchmark's solves. Bisection stops early there, while validation requires a fixed number
          of evaluations, so it rejects those test problems.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", -0.9, 0.9, 0.1), ParamAxis("b", 1.1, 1.9, 0.1)),
                summary=(
                    "The interval has 1 kink between its bounds, and the root lies on the straight line before that "
                    "kink."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("d", -0.9, 0.9, 0.1), ParamAxis("b", 1.5, 30.0, 0.1, ParamNotation.POW2)),
                n_tuples=360,
                summary=(
                    "The interval holds from a few kinks to about a billion. The wider the interval, the harder the "
                    "test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = TriangleWaveParamConditions
        if not -1.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_BETWEEN_MINUS_1_AND_1)
        elif not b > 0.0:
            return ParamTupleValidity.new_invalid(conditions.B_IS_POSITIVE)
        elif not self.parametrized_fun(b, 0.0, d, b) < 0.0:
            return ParamTupleValidity.new_invalid(conditions.WAVE_LIES_BELOW_LEVEL_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.5, "b": 3.0}, x=0.0, c=0.0, expected=0.5),  # the maximum at 0
        FormulaTestCase.value(params={"d": 0.5, "b": 3.0}, x=0.25, c=0.0, expected=0.0),  # the root on the 1st line
        FormulaTestCase.value(params={"d": 0.5, "b": 3.0}, x=1.0, c=0.0, expected=-1.5),  # the minimum at 1
        FormulaTestCase.value(params={"d": 0.5, "b": 3.0}, x=1.75, c=0.0, expected=0.0),  # the root on the 2nd line
        FormulaTestCase.value(params={"d": 0.5, "b": 3.0}, x=0.75, c=0.5, expected=0.0),  # c moves the 1st root
        FormulaTestCase.value(params={"d": -0.5, "b": 1.0}, x=0.75, c=0.0, expected=0.0),  # the root at a level below 0
        FormulaTestCase.invalid(params={"d": -1.0, "b": 1.0}),  # the level at the minima
        FormulaTestCase.invalid(params={"d": 1.0, "b": 1.0}),  # the level at the maxima
        FormulaTestCase.invalid(params={"d": 0.5, "b": -1.0}),
        FormulaTestCase.invalid(params={"d": 0.5, "b": 2.0}),  # the wave above the level at b
        FormulaTestCase.invalid(params={"d": 0.5, "b": 1.75}),  # the root on the upper bound
        FormulaTestCase.interval_bounds(params={"d": 0.5, "b": 3.0}, expected=(0.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TriangleWavePresentation(FormulaPresentation, formula=TriangleWave):
    """This class declares what a reader sees of `TriangleWave`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning=r"The level, between the wave's extrema $-1$ and 1."),
        ParamPresentation(
            "b",
            latex_symbol="b",
            meaning=(
                r"The upper bound of the interval; at $\c = 0$, the wave has a kink at every whole number, so a larger "
                r"$\param{b}$ adds kinks."
            ),
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"(1 - \param{d}) - 4 \left| \frac{\tmp{u}}{2} "
        r"- \left\lfloor \frac{\tmp{u}}{2} + \frac{1}{2} \right\rfloor \right|"
    )
    interval = r"[0, \param{b}]"
    summary = (
        "The triangle wave minus a level: straight lines that fall and rise in turn and meet at kinks. Each line "
        "between 2 kinks holds 1 root."
    )
    notes = (
        r"The triangle wave has period 2. Its maxima, of value 1, lie where $\x - \c$ is an even integer, and its "
        r"minima, of value $-1$, where $\x - \c$ is an odd integer.",
        r"The formula subtracts the level $\param{d}$ from 1 first, so that it loses no precision to cancellation next "
        "to a root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
