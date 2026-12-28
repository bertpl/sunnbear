"""This formula is the Shubert function in 1 dimension minus a level: a periodic sum of 5 cosines."""

import math

from sunnbear._core.problems.catalog.presentation_notes import (
    c_range_too_narrow_reason,
    every_root_moves_by_c_note,
    offset_from_root_note,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.double_double import DD_PI, DoubleDouble
from sunnbear._core.utils.math_functions import argument_minus_sine, nearest_multiple_index_and_offset, offset_from_root

# The Shubert function has 1 lowest minimum in each period of 2*pi. `_X_OF_LOWEST_MINIMUM` is the x-value of the one
# closest to 0, rounded to the nearest float.
_X_OF_LOWEST_MINIMUM = -1.425128428319761

# `_DD_TWO_PI` is 2*pi as a double-double, so that subtracting many periods from an offset keeps the offset's digits.
_DD_TWO_PI = DoubleDouble(2.0 * DD_PI.hi, 2.0 * DD_PI.lo)

# `_LOWEST_D` is the smallest distance of the level above the function's lowest value. For a lower level, candidate
# validation finds no range of ``c`` that is wide enough.
_LOWEST_D = 2.0**-30


class ShubertFunctionParamConditions(ParamConditionsEnum):
    """`ShubertFunctionParamConditions` holds the conditions on the parameters of `ShubertFunction`."""

    N_IS_NON_NEGATIVE_INTEGER = r"$\param{n}$ is an integer of at least 0"
    LEVEL_IS_AWAY_FROM_LOWEST_VALUE = (
        r"$\param{d} \ge 2^{-30}$, so that the level lies away from the function's lowest value, "
        rf"{c_range_too_narrow_reason()}"
    )
    D2_IS_POSITIVE_AND_SHORTER_THAN_PERIOD = (
        r"$0 < \param{d2} < 2 \pi$, so that the interval reaches less than 1 period beyond the last whole one"
    )
    FUNCTION_IS_POSITIVE_AT_UPPER_BOUND = (
        r"$f$ is positive at the upper bound, for $\c = 0$, so that $f$ changes sign on the interval"
    )


class ShubertFunction(Formula):
    """`ShubertFunction` is ``F(x - c) - (y0 + d)`` on ``[m, m + 2*pi*n + d2]``, with the Shubert function ``F``.

    ``F(u) = cos(2*u + 1) + 2*cos(3*u + 2) + 3*cos(4*u + 3) + 4*cos(5*u + 4) + 5*cos(6*u + 5)`` has the period ``2*pi``.
    Each period has 6 valleys of different depths. The lowest one has its minimum ``y0 = -12.8708...`` at
    ``m = -1.4251...``. The highest value of ``F`` lies 27.38 above ``y0``.

    - ``n`` is the number of whole periods in the interval, an integer of at least 0.
    - ``d`` is the distance of the level above ``y0``, at least 2^-30. Up to about ``d = 4.35``, the level only
      crosses the deepest valley of each period. From about ``d = 10.3`` to ``d = 15.7``, it crosses all 6 valleys, and
      f has 12 roots per period.
    - ``d2``, above 0 and below ``2*pi``, is the interval's length beyond the last whole period.

    A tuple is valid only when f is positive at the upper bound, at ``c = 0``.

    The interval starts at a lowest minimum, so f is ``-d`` at the lower bound, at ``c = 0``.

    ``c`` shifts x, so every root moves by ``c``.

    References:
        - Shubert, B. O. (1972). A sequential method seeking the global maximum of a function. SIAM Journal on Numerical
          Analysis 9(3), 379-388, to which the function is attributed. https://doi.org/10.1137/0709036
        - Jamil, M., & Yang, X.-S. (2013). A literature survey of benchmark functions for global optimisation problems.
          International Journal of Mathematical Modelling and Numerical Optimisation 4(2), 150-194, function 135, for
          the definition; ``F`` is that function in 1 dimension. https://doi.org/10.1504/IJMMNO.2013.055204
    """

    number = (2, 15, 8)
    name = "Shubert function"
    stable_id = "zwdrnitt"
    param_names = ("n", "d", "d2")
    param_conditions = (ShubertFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float, d2: float) -> float:
        """Evaluate the height of ``F(x - c)`` above ``y0``, minus ``d``.

        The height is a sum over the 5 cosines, computed from the offset of x from a lowest minimum. At a low level,
        subtracting ``y0`` from ``F(x - c)`` would cancel most digits.
        """
        offset = offset_from_root(x, c, _X_OF_LOWEST_MINIMUM)
        # F has the period 2*pi, so the offset can be measured from the lowest minimum that is nearest to x. This keeps
        # the offset small, because the rounding errors of the sum below grow with the offset.
        offset = nearest_multiple_index_and_offset(offset, _DD_TWO_PI)[1].hi
        # Between the minimum and x, the i-th cosine changes by -2*cos(phase)*sin(angle/2)^2 - sin(phase)*sin(angle),
        # with the loop's `phase` and `angle`. Next to the minimum, the 5 terms i*sin(phase)*sin(angle) would cancel.
        # The slope of F is 0 at the minimum, so the sum of i*sin(phase)*angle is 0, and angle - sin(angle) can replace
        # -sin(angle).
        height = 0.0
        for i in range(1, 6):
            phase = (i + 1) * _X_OF_LOWEST_MINIMUM + i
            angle = (i + 1) * offset
            cosine_part = 2.0 * i * (math.cos(phase) * math.sin(0.5 * angle) ** 2)
            sine_part = i * math.sin(phase) * argument_minus_sine(angle)
            height += sine_part - cosine_part
        return height - d

    def interval_bounds(self, n: float, d: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[m, m + 2*pi*n + d2]``, which starts at a lowest minimum."""
        return (_X_OF_LOWEST_MINIMUM, _X_OF_LOWEST_MINIMUM + 2.0 * math.pi * n + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 with a level next to the lowest value, and 2 with a level at any height.

        - Next to the lowest value, less than 1 period: ``n = 0``, and ``d`` from 2^-30 to 1, where the level has 1
          root.
        - Next to the lowest value, many periods: ``n`` from 1 to 2^20, and ``d`` from 2^-30 to 1.
        - Any level, a few periods: ``n`` from 1 to 2^5, and ``d`` from 1 to 28.
        - Any level, many periods: ``n`` from 2^5 to 2^30, and ``d`` from 1 to 28.

        ``d2`` runs from 0 to 6.5 in each of them. `check_param_tuple_validity` drops the tuples in which ``d2`` is 0 or
        longer than a period, and those whose level lies above the function's value at the upper bound, as every level
        above the function's highest value does.
        """
        low_level_axis = ParamAxis("d", -30.0, 0.0, 0.5, ParamNotation.POW2)
        any_level_axis = ParamAxis("d", 1.0, 28.0, 0.5)
        d2_axis = ParamAxis("d2", 0.0, 6.5, 0.25)
        return (
            ParamSubsetGrid(
                axes=(ParamAxis("n", 0.0, 0.0, 1.0), low_level_axis, d2_axis),
                n_tuples=70,
                summary=(
                    "The interval holds less than 1 period, and the level lies close to the function's lowest value. "
                    "The closer, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    low_level_axis,
                    d2_axis,
                ),
                n_tuples=70,
                summary=(
                    "The interval holds from 1 to extremely many periods, and the level lies close to the function's "
                    "lowest value, so the level only crosses the deepest valley of each period, near its bottom."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 5.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    any_level_axis,
                    d2_axis,
                ),
                n_tuples=180,
                summary=(
                    "The interval holds a few periods, and the level lies anywhere between the function's lowest and "
                    "highest value."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 5.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    any_level_axis,
                    d2_axis,
                ),
                n_tuples=240,
                summary=(
                    "The interval holds many periods, up to extremely many, and the level lies anywhere between the "
                    "function's lowest and highest value. Levels halfway up are the hardest. With still more periods, "
                    "some test problems are easier."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ShubertFunctionParamConditions
        if not (n >= 0.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_NON_NEGATIVE_INTEGER)
        elif not d >= _LOWEST_D:
            return ParamTupleValidity.new_invalid(conditions.LEVEL_IS_AWAY_FROM_LOWEST_VALUE)
        elif not 0.0 < d2 < 2.0 * math.pi:
            return ParamTupleValidity.new_invalid(conditions.D2_IS_POSITIVE_AND_SHORTER_THAN_PERIOD)
        elif not self._has_opposite_signs_at_bounds(n, d, d2):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_POSITIVE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"n": 0.0, "d": 2.0, "d2": 0.5}, x=_X_OF_LOWEST_MINIMUM, c=0.0, expected=-2.0
        ),  # the lowest minimum
        # a lowest minimum 2^20 periods further
        FormulaTestCase.value(
            params={"n": 0.0, "d": 2.0, "d2": 0.5},
            x=_X_OF_LOWEST_MINIMUM + 2.0**21 * math.pi,
            c=0.0,
            expected=-2.0,
        ),
        # F(0) is cos(1) + 2*cos(2) + 3*cos(3) + 4*cos(4) + 5*cos(5), and y0 is -12.870885497725685
        FormulaTestCase.value(params={"n": 0.0, "d": 2.0, "d2": 0.5}, x=0.0, c=0.0, expected=6.412653084559887),
        # F(pi) is cos(1) - 2*cos(2) + 3*cos(3) - 4*cos(4) + 5*cos(5)
        FormulaTestCase.value(params={"n": 0.0, "d": 2.0, "d2": 0.5}, x=math.pi, c=0.0, expected=13.306389397657352),
        # c moves the curve, and F has the period 2*pi, so f is F(0) - (y0 + d)
        FormulaTestCase.value(params={"n": 0.0, "d": 2.0, "d2": 0.5}, x=0.25, c=0.25, expected=6.412653084559887),
        FormulaTestCase.value(
            params={"n": 0.0, "d": 2.0, "d2": 0.5}, x=8.0 * math.pi, c=0.0, expected=6.412653084559887
        ),
        # next to the lowest minimum, F - y0 is about 160.6*offset^2; mpmath computed the value
        FormulaTestCase.value(
            params={"n": 0.0, "d": 2.0**-30, "d2": 0.5},
            x=_X_OF_LOWEST_MINIMUM + 2.0**-18,
            c=0.0,
            expected=1.4064181804935511e-09,
            atol=0.0,
        ),
        FormulaTestCase.invalid(params={"n": -1.0, "d": 2.0, "d2": 0.5}),
        FormulaTestCase.invalid(params={"n": 0.5, "d": 2.0, "d2": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.0, "d2": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 2.0**-31, "d2": 0.5}),  # the level too close to the lowest value
        FormulaTestCase.invalid(params={"n": 1.0, "d": 2.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 2.0, "d2": -0.25}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 2.0, "d2": 6.5}),  # more than 1 period
        FormulaTestCase.invalid(params={"n": 1.0, "d": 5.0, "d2": 1.25}),  # the upper bound in a valley below the level
        FormulaTestCase.interval_bounds(
            params={"n": 2.0, "d": 2.0, "d2": 0.5},
            expected=(_X_OF_LOWEST_MINIMUM, _X_OF_LOWEST_MINIMUM + 4.0 * math.pi + 0.5),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ShubertFunctionPresentation(FormulaPresentation, formula=ShubertFunction):
    """This class declares what a reader sees of `ShubertFunction`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of whole periods in the interval."),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                "The distance of the level above the function's lowest value. The function's highest value lies 27.38 "
                "above its lowest value."
            ),
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning="How far the interval reaches beyond the last whole period."
        ),
    )
    definitions = (
        (r"\tmp{m}", r"-1.4251\ldots"),
        (r"\fn{F}(\x)", r"\sum_{i=1}^{5} i \cos((i + 1) \x + i)"),
        (r"\tmp{y_0}", r"\fn{F}(\tmp{m}) = -12.8708\ldots"),
    )
    expression = r"\fn{F}(\x - \c) - (\tmp{y_0} + \param{d})"
    interval = r"[\tmp{m}, \tmp{m} + 2 \pi \param{n} + \param{d2}]"
    summary = (
        "The Shubert function minus a level: a sum of 5 cosines with 6 valleys of different depths in each period. A "
        "low level only crosses the deepest valley of each period, and a level halfway up crosses all of them."
    )
    notes = (
        r"$\fn{F}$ has the period $2 \pi$. Its lowest value is $\tmp{y_0}$, and $\tmp{m}$ is the location of the "
        r"lowest minimum that is closest to 0.",
        every_root_moves_by_c_note(),
        r"$f$ is computed as $$\sum_{i=1}^{5} i \left(\sin(\phi_i) (\Delta_i - \sin(\Delta_i)) - 2 \cos(\phi_i) "
        r"\sin^2\left(\frac{\Delta_i}{2}\right)\right) - \param{d},$$ with $\phi_i = (i + 1) \tmp{m} + i$ and "
        r"$\Delta_i = (i + 1) \Delta$, where $\Delta$ is the offset from the lowest minimum. The sum is the function's "
        r"height above $\tmp{y_0}$. At a low level, subtracting $\tmp{y_0}$ from $\fn{F}(\x - \c)$ would cancel most "
        r"digits.",
        r"The terms $i \sin(\phi_i) \Delta_i$ add up to 0, because the slope of $\fn{F}$ is 0 at $\tmp{m}$, so adding "
        r"these terms doesn't change the sum. With them, $-\sin(\Delta_i)$ becomes $\Delta_i - \sin(\Delta_i)$, which "
        r"is computed without cancellation. Without the added terms, the 5 sines would cancel next to the minimum.",
        offset_from_root_note(r"\tmp{m}", root_name="the lowest minimum"),
        r"The nearest multiple of $2 \pi$ is then subtracted from $\Delta$, because the rounding errors of the terms "
        r"$i \sin(\phi_i) \Delta_i$ grow with $\Delta$. This subtraction is computed with about 32 digits.",
        r"The function is used to test minimizers. At $\c = 0$, the interval starts at a lowest minimum, so $f$ is "
        r"$-\param{d}$ at the lower bound.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
