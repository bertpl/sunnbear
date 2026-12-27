"""This formula is the Shubert function in 1 dimension minus a level: a periodic sum of 5 cosines."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note, offset_from_root_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import argument_minus_sine, offset_from_root

# `_LOWEST_MINIMUM_X` is the x-value of the lowest minimum of ``F`` that is closest to 0, rounded to the nearest float.
# ``F`` has the same minimum again at every multiple of 2*pi from there.
_LOWEST_MINIMUM_X = -1.425128428319761

# These 2 constants split 2*pi, so that a multiple of 2*pi is subtracted from an offset in 2 steps, which keep the
# offset's digits:
# - `_TWO_PI_HIGH` is 201/32, which has only 8 bits, so its product with a number of periods below 2^45 is exact;
# - `_TWO_PI_LOW` is the rest of 2*pi, accurate to 1 unit in the last place. Its product is rounded, but is about 3000
#   times smaller.
_TWO_PI_HIGH = 6.28125
_TWO_PI_LOW = 0.0019353071795864769


class ShubertFunction(Formula):
    """`ShubertFunction` is ``F(x - c) - (y0 + d)`` on ``[m, m + 2*pi*n + d2]``, with the Shubert function ``F``.

    ``F(u) = cos(2*u + 1) + 2*cos(3*u + 2) + 3*cos(4*u + 3) + 4*cos(5*u + 4) + 5*cos(6*u + 5)`` has the period ``2*pi``.
    Each period has 6 valleys of different depths. The lowest one has its minimum ``y0 = -12.8708...`` at
    ``m = -1.4251...``. The highest value of ``F`` lies 27.38 above ``y0``.

    - ``n`` is the number of whole periods in the interval, an integer of at least 0.
    - ``d`` is the distance of the level above ``y0``. Up to about ``d = 4.35``, the level only cuts the deepest valley
      of each period. From about ``d = 10.3`` to ``d = 15.7``, it cuts all 6 valleys, and has 12 roots per period.
    - ``d2`` is the distance that the interval reaches beyond the last whole period, above 0 and below ``2*pi``.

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

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float, d2: float) -> float:
        """Evaluate the height of ``F(x - c)`` above ``y0``, minus ``d``.

        The height is a sum over the 5 cosines, computed from the offset of x from a lowest minimum. At a low level,
        subtracting ``y0`` from ``F(x - c)`` would cancel most digits.
        """
        offset = offset_from_root(x, c, _LOWEST_MINIMUM_X)
        # F has the period 2*pi, so the offset is taken from the nearest lowest minimum. The loop below adds 5 terms
        # that grow with the offset and whose sum is 0, so their rounding errors would grow with it as well.
        n_periods = round(offset / (2.0 * math.pi))
        offset = (offset - n_periods * _TWO_PI_HIGH) - n_periods * _TWO_PI_LOW
        # Between the minimum and x, the i-th cosine changes by -2*cos(phase)*sin(angle/2)^2 - sin(phase)*sin(angle).
        # Next to the minimum, the 5 terms i*sin(phase)*sin(angle) would cancel. The slope of F is 0 at the minimum, so
        # the sum of i*sin(phase)*angle is 0, and angle - sin(angle) can replace -sin(angle).
        height = 0.0
        for i in range(1, 6):
            phase = (i + 1) * _LOWEST_MINIMUM_X + i
            angle = (i + 1) * offset
            cosine_part = 2.0 * i * (math.cos(phase) * math.sin(0.5 * angle) ** 2)
            sine_part = i * math.sin(phase) * argument_minus_sine(angle)
            height += sine_part - cosine_part
        return height - d

    def interval_bounds(self, n: float, d: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[m, m + 2*pi*n + d2]``, which starts at a lowest minimum."""
        return (_LOWEST_MINIMUM_X, _LOWEST_MINIMUM_X + 2.0 * math.pi * n + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 with a level next to the lowest value, and 2 with a level at any height.

        ``d2`` runs from 0.25 to 6 in each of them.

        - Next to the lowest value, less than 1 period: ``n = 0``, and ``d`` from 2^-20 to 1.
        - Next to the lowest value, many periods: ``n`` from 1 to 2^20, and ``d`` from 2^-20 to 1.
        - Any level, a few periods: ``n`` from 1 to 2^5, and ``d`` from 1 to 27.
        - Any level, many periods: ``n`` from 2^5 to 2^30, and ``d`` from 1 to 27. The test problems get harder up to
          about 2^26 periods, and no harder beyond 2^30, so ``n`` stops there.
        """
        low_level_axis = ParamAxis("d", -20.0, 0.0, 0.5, ParamNotation.POW2)
        any_level_axis = ParamAxis("d", 1.0, 27.0, 0.5)
        d2_axis = ParamAxis("d2", 0.25, 6.0, 0.25)
        return (
            ParamSubsetGrid(
                axes=(ParamAxis("n", 0.0, 0.0, 1.0), low_level_axis, d2_axis),
                n_tuples=60,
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
                n_tuples=60,
                summary=(
                    "The interval holds from 1 to extremely many periods, and the level lies close to the function's "
                    "lowest value, so it only cuts the bottom of each period's deepest valley."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 5.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    any_level_axis,
                    d2_axis,
                ),
                n_tuples=150,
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
                n_tuples=200,
                summary=(
                    "The interval holds many periods, up to extremely many, and the level lies anywhere between the "
                    "function's lowest and highest value. Levels halfway up are the hardest."
                ),
            ),
        )

    def is_param_tuple_valid(self, n: float, d: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if n >= 0.0 and n == math.floor(n) and d > 0.0 and 0.0 < d2 < 2.0 * math.pi:
            return self._has_opposite_signs_at_bounds(n, d, d2)
        else:
            return False

    test_cases = (
        FormulaTestCase.value(
            params={"n": 0.0, "d": 2.0, "d2": 0.5}, x=_LOWEST_MINIMUM_X, c=0.0, expected=-2.0
        ),  # the lowest minimum
        # a lowest minimum 2^20 periods further
        FormulaTestCase.value(
            params={"n": 0.0, "d": 2.0, "d2": 0.5},
            x=_LOWEST_MINIMUM_X + 2.0**21 * math.pi,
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
            params={"n": 0.0, "d": 2.0**-40, "d2": 0.5},
            x=_LOWEST_MINIMUM_X + 2.0**-20,
            c=0.0,
            expected=1.4519917633524259e-10,
            atol=0.0,
        ),
        FormulaTestCase.invalid(params={"n": -1.0, "d": 2.0, "d2": 0.5}),
        FormulaTestCase.invalid(params={"n": 0.5, "d": 2.0, "d2": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.0, "d2": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 2.0, "d2": -0.25}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 2.0, "d2": 6.5}),  # more than 1 period
        FormulaTestCase.invalid(params={"n": 1.0, "d": 5.0, "d2": 1.25}),  # the upper bound in a valley below the level
        FormulaTestCase.interval_bounds(
            params={"n": 2.0, "d": 2.0, "d2": 0.5},
            expected=(_LOWEST_MINIMUM_X, _LOWEST_MINIMUM_X + 4.0 * math.pi + 0.5),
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
                "above it."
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
        "low level only cuts the deepest valley of each period, and a level halfway up cuts all of them."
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
        r"The terms $i \sin(\phi_i) \Delta_i$ add up to 0, because the slope of $\fn{F}$ is 0 at $\tmp{m}$. They turn "
        r"$-\sin(\Delta_i)$ into $\Delta_i - \sin(\Delta_i)$, which is computed without cancellation. Without them, "
        r"the 5 sines would cancel next to the minimum.",
        offset_from_root_note(r"\tmp{m}", root_name="the lowest minimum"),
        r"The nearest multiple of $2 \pi$ is then subtracted from $\Delta$, in 2 steps that keep its digits, because "
        r"the rounding errors of the terms $i \sin(\phi_i) \Delta_i$ grow with $\Delta$.",
        r"The function is used to test minimizers. At $\c = 0$, the interval starts at a lowest minimum, so $f$ is "
        r"$-\param{d}$ at the lower bound.",
    )
    param_conditions = (
        r"$\param{n}$ is an integer of at least 0",
        r"$\param{d} > 0$",
        r"$0 < \param{d2} < 2 \pi$, so that the interval reaches less than 1 period beyond the last whole one",
        r"$f$ is positive at the upper bound, for $\c = 0$, so that $f$ changes sign on the interval",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
