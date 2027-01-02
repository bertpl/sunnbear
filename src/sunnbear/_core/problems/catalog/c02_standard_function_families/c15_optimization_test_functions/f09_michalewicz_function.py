"""This formula is the Michalewicz function in 1 dimension minus a level: narrow valleys and hills on a flat curve."""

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
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import offset_from_root

# `_X_OF_FIRST_VALLEY_CENTER` is pi/sqrt(2), about 2.2214: the center of the function's first valley, where x^2/pi is
# pi/2.
_X_OF_FIRST_VALLEY_CENTER = math.pi / math.sqrt(2.0)

# `_HIGHEST_M` and `_HIGHEST_D2` limit how narrow the valleys are and how far the interval reaches right of the first
# one. For a higher value, candidate validation finds no range of ``c`` that is wide enough.
_HIGHEST_M = 2.0**40
_HIGHEST_D2 = 2.0**20


class MichalewiczFunctionParamConditions(ParamConditionsEnum):
    """`MichalewiczFunctionParamConditions` holds the conditions on the parameters of `MichalewiczFunction`."""

    M_IS_POSITIVE_INTEGER = r"$\param{m}$ is an integer of at least 1"
    VALLEYS_ARE_WIDE_ENOUGH = (
        rf"$\param{{m}} \le 2^{{40}}$, so that the valleys are wide enough, {c_range_too_narrow_reason()}"
    )
    D_IS_POSITIVE = r"$\param{d} > 0$"
    D1_IS_NOT_NEGATIVE_AND_INTERVAL_STARTS_AT_0_OR_ABOVE = (
        r"$0 \le \param{d1} \le \tmp{v}$, so that the interval starts at 0 or above"
    )
    D2_IS_NOT_NEGATIVE = r"$\param{d2} \ge 0$"
    INTERVAL_IS_NARROW_ENOUGH = (
        rf"$\param{{d2}} \le 2^{{20}}$, so that the interval is narrow enough, {c_range_too_narrow_reason()}"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f(\tmp{v} - \param{d1}, 0)$ and $f(\tmp{v} + \param{d2}, 0)$ have opposite signs, so 1 of the bounds lies "
        "in a valley, below the level"
    )


class MichalewiczFunction(Formula):
    """`MichalewiczFunction` is ``F(x - c) + d`` on ``[v - d1, v + d2]``, with the Michalewicz function ``F``.

    ``F(u) = -sin(u)*sin(u^2/pi)^(2*m)`` is the function in 1 dimension.

    The power is 1 where ``u^2/pi`` is an odd multiple of ``pi/2``, and falls toward 0 on both sides of such a point,
    faster for a larger ``m``. So ``F`` is nearly flat, except for a valley or a hill around each of these points:

    - ``v = pi/sqrt(2)``, about 2.2214, is the center of the first valley, the only one between 0 and ``pi``. ``F(v)``
      is about -0.7957.
    - Right of ``pi`` follow 3 hills, then 5 valleys, 7 hills and so on. They get narrower and closer together with the
      distance from 0.

    The parameters set the function, the level and the interval:

    - ``m`` is a whole number from 1 to 2^40. The larger it is, the narrower the valleys and hills. Its usual value is
      10.
    - ``d`` is how far the level ``-d`` lies below 0, the value of the flat part.
    - ``d1`` and ``d2`` are the distances from ``v`` to the bounds of the interval. A tuple is valid only when f has
      opposite signs at the 2 bounds, at ``c = 0``. ``d2`` is at most 2^20.

    ``c`` shifts x, so the center of the first valley lies at ``x = v + c``.

    References:
        - Surjanovic, S., & Bingham, D. Virtual Library of Simulation Experiments: Michalewicz function, for the
          definition. https://www.sfu.ca/~ssurjano/michal.html
    """

    number = (2, 15, 9)
    name = "Michalewicz function"
    stable_id = "r4nv4zpj"
    param_names = ("m", "d", "d1", "d2")
    param_conditions = (MichalewiczFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, m: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``F(x - c) + d``, and compute the power from ``cos(u^2/pi)^2`` where that square is small.

        The power multiplies the relative rounding error of its base ``sin(u^2/pi)^2`` by ``m``.

        Next to the center of a valley, the base is close to 1, and its rounding error would be large compared with the
        distance between the base and 1. That distance is ``cos(u^2/pi)^2``, which the offset of x from the center gives
        with full precision.
        """
        offset_from_first_valley_center = offset_from_root(x, c, _X_OF_FIRST_VALLEY_CENTER)
        u = _X_OF_FIRST_VALLEY_CENTER + offset_from_first_valley_center
        # v^2/pi is pi/2, so u^2/pi - pi/2 is (u - v)*(u + v)/pi, and the square of its sine is cos(u^2/pi)^2
        squared_cosine = math.sin(offset_from_first_valley_center * (u + _X_OF_FIRST_VALLEY_CENTER) / math.pi) ** 2
        if squared_cosine < 0.5:
            power = math.exp(m * math.log1p(-squared_cosine))
        else:
            # next to u = 0, the squared cosine is close to 1, so 1 minus it would lose the digits of the small base
            power = (math.sin(u * u / math.pi) ** 2) ** m
        return d - math.sin(u) * power

    def interval_bounds(self, m: float, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[v - d1, v + d2]``."""
        return (_X_OF_FIRST_VALLEY_CENTER - d1, _X_OF_FIRST_VALLEY_CENTER + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 on the left side of the first valley, 1 on its right side, and 1 across many valleys.

        - Left of the valley, a deep level: ``m`` from 1 to 2^30, ``d`` from 0.05 to 0.8, and ``d1`` from 0.5 to 2.3.
        - Left of the valley, next to the flat part: ``m`` from 1 to 2^40, ``d`` from 2^-100 to 2^-10, and ``d1`` from
          0.5 to 2.3.
        - Right of the valley: ``m`` from 1 to 2^40, ``d`` from 2^-100 to 1/4, and ``d2`` from 0.3 to 2.
        - Many valleys: ``m`` from 1 to 2^14, ``d`` from 2^-100 to 1/2, and ``d2`` from 2 to 2^20.

        In every recipe except the one across many valleys, the interval holds 1 root, on the side of the first valley.

        ``m`` goes far beyond its usual value of 10, because a narrower valley gives harder test problems.

        `check_param_tuple_validity` drops the tuples whose level lies below the bottom of the valley, and those whose
        interval starts below 0.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("m", 0.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", 0.05, 0.8, 0.05),
                    ParamAxis("d1", 0.5, 2.3, 0.1),
                    ParamAxis("d2", 0.0, 0.0, 1.0),
                ),
                n_tuples=100,
                summary=(
                    "The interval ends at the bottom of the valley, and the level lies clearly below the flat part. "
                    "The valley ranges from wide to very narrow."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m", 0.0, 40.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -100.0, -10.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.5, 2.3, 0.1),
                    ParamAxis("d2", 0.0, 0.0, 1.0),
                ),
                n_tuples=160,
                summary=(
                    "The interval ends at the bottom of the valley, and the level lies extremely close to the flat "
                    "part. The narrower the valley, the harder the test problems. A level still closer to the flat "
                    "part is only slightly harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m", 0.0, 40.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -100.0, -2.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.0, 0.0, 1.0),
                    ParamAxis("d2", 0.3, 2.0, 0.05),
                ),
                n_tuples=110,
                summary=(
                    "The interval starts at the bottom of the valley and ends on the flat part right of it, or on the "
                    "next hill. Except among the widest valleys, narrower ones give harder test problems. A level "
                    "still closer to the flat part is only slightly harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m", 0.0, 14.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -100.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.0, 0.0, 1.0),
                    ParamAxis("d2", 1.0, 20.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The interval starts at the bottom of the valley and reaches across the hills and valleys right of "
                    "it, from 1 hill to extremely many of both. A level still closer to the flat part is only "
                    "slightly harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, m: float, d: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = MichalewiczFunctionParamConditions
        if not (m >= 1.0 and m == math.floor(m)):
            return ParamTupleValidity.new_invalid(conditions.M_IS_POSITIVE_INTEGER)
        elif not m <= _HIGHEST_M:
            return ParamTupleValidity.new_invalid(conditions.VALLEYS_ARE_WIDE_ENOUGH)
        elif not d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_POSITIVE)
        elif not 0.0 <= d1 <= _X_OF_FIRST_VALLEY_CENTER:
            return ParamTupleValidity.new_invalid(conditions.D1_IS_NOT_NEGATIVE_AND_INTERVAL_STARTS_AT_0_OR_ABOVE)
        elif not d2 >= 0.0:
            return ParamTupleValidity.new_invalid(conditions.D2_IS_NOT_NEGATIVE)
        elif not d2 <= _HIGHEST_D2:
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_IS_NARROW_ENOUGH)
        elif not self._has_opposite_signs_at_bounds(m, d, d1, d2):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at the center of the valley, the power is 1 for every m
        FormulaTestCase.value(
            params={"m": 2.0**40, "d": 0.5, "d1": 2.2, "d2": 0.0},
            x=math.pi / math.sqrt(2.0),
            c=0.0,
            expected=0.5 - math.sin(math.pi / math.sqrt(2.0)),
        ),
        # at u = pi/2, sin(u) is 1 and sin(u^2/pi)^2 is 1/2
        FormulaTestCase.value(
            params={"m": 3.0, "d": 0.5, "d1": 2.2, "d2": 0.0}, x=0.5 * math.pi, c=0.0, expected=0.375
        ),
        # at u = pi/sqrt(6), sin(u^2/pi)^2 is 1/4
        FormulaTestCase.value(
            params={"m": 2.0, "d": 0.5, "d1": 2.2, "d2": 0.0},
            x=math.pi / math.sqrt(6.0),
            c=0.0,
            expected=0.5 - 0.0625 * math.sin(math.pi / math.sqrt(6.0)),
        ),
        # at u = pi/sqrt(3), sin(u^2/pi)^2 is 3/4
        FormulaTestCase.value(
            params={"m": 2.0, "d": 0.5, "d1": 2.2, "d2": 0.0},
            x=math.pi / math.sqrt(3.0),
            c=0.0,
            expected=0.5 - 0.5625 * math.sin(math.pi / math.sqrt(3.0)),
        ),
        # at u = pi*sqrt(3/2), the center of the first hill, the power is 1 and sin(u) is negative
        FormulaTestCase.value(
            params={"m": 10.0, "d": 0.5, "d1": 0.0, "d2": 2.0},
            x=math.pi * math.sqrt(1.5),
            c=0.0,
            expected=0.5 - math.sin(math.pi * math.sqrt(1.5)),
        ),
        FormulaTestCase.value(params={"m": 10.0, "d": 0.5, "d1": 2.2, "d2": 0.0}, x=0.0, c=0.0, expected=0.5),
        # c moves the function, so f is F(pi/2) + d
        FormulaTestCase.value(
            params={"m": 3.0, "d": 0.5, "d1": 2.2, "d2": 0.0}, x=0.5 * math.pi + 0.25, c=0.25, expected=0.375
        ),
        FormulaTestCase.invalid(params={"m": 0.0, "d": 0.5, "d1": 2.2, "d2": 0.0}),
        FormulaTestCase.invalid(params={"m": 1.5, "d": 0.5, "d1": 2.2, "d2": 0.0}),
        FormulaTestCase.invalid(params={"m": 2.0**41, "d": 0.5, "d1": 2.2, "d2": 0.0}),
        FormulaTestCase.invalid(params={"m": 10.0, "d": 0.0, "d1": 2.2, "d2": 0.0}),
        FormulaTestCase.invalid(params={"m": 10.0, "d": 0.5, "d1": -0.1, "d2": 0.75}),
        FormulaTestCase.invalid(params={"m": 10.0, "d": 0.5, "d1": 2.25, "d2": 0.0}),  # a lower bound below 0
        FormulaTestCase.invalid(params={"m": 10.0, "d": 0.5, "d1": 2.2, "d2": -0.1}),
        FormulaTestCase.invalid(params={"m": 10.0, "d": 0.5, "d1": 0.0, "d2": 2.0**21}),
        FormulaTestCase.invalid(params={"m": 10.0, "d": 0.8, "d1": 2.2, "d2": 0.0}),  # F(v) is about -0.7957
        FormulaTestCase.interval_bounds(
            params={"m": 10.0, "d": 0.5, "d1": 2.0, "d2": 0.0},
            expected=(math.pi / math.sqrt(2.0) - 2.0, math.pi / math.sqrt(2.0)),
        ),
        FormulaTestCase.interval_bounds(
            params={"m": 10.0, "d": 0.5, "d1": 0.0, "d2": 2.0},
            expected=(math.pi / math.sqrt(2.0), math.pi / math.sqrt(2.0) + 2.0),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class MichalewiczFunctionPresentation(FormulaPresentation, formula=MichalewiczFunction):
    """This class declares what a reader sees of `MichalewiczFunction`."""

    param_presentations = (
        ParamPresentation(
            "m",
            latex_symbol="m",
            meaning=(
                "A whole number. The larger it is, the narrower the valleys and hills, and the flatter the rest. Its "
                "usual value is 10."
            ),
        ),
        ParamPresentation("d", latex_symbol="d", meaning="How far the level lies below 0, the value of the flat part."),
        ParamPresentation(
            "d1",
            latex_symbol="d_1",
            meaning=r"How far the interval reaches left of $\tmp{v}$, the center of the first valley.",
        ),
        ParamPresentation(
            "d2",
            latex_symbol="d_2",
            meaning=(
                r"How far the interval reaches right of $\tmp{v}$, the center of the first valley. Above about 1.6, "
                "the interval also holds the top of a hill, and above about 4.4, further valleys."
            ),
        ),
    )
    definitions = (
        (r"\tmp{v}", r"\frac{\pi}{\sqrt{2}}"),
        (r"\fn{F}(\x)", r"-\sin(\x) \sin^{2 \param{m}}\left(\frac{\x^2}{\pi}\right)"),
    )
    expression = r"\fn{F}(\x - \c) + \param{d}"
    interval = r"[\tmp{v} - \param{d1}, \tmp{v} + \param{d2}]"
    summary = (
        "The Michalewicz function minus a level below 0: valleys and hills, from wide to extremely narrow, on a curve "
        "that is nearly flat between them."
    )
    notes = (
        every_root_moves_by_c_note(),
        r"$\tmp{v}$ is about 2.2214. There, $\frac{\x^2}{\pi}$ is $\frac{\pi}{2}$, so the power is 1, and $\fn{F}$ is "
        r"about -0.7957. At every other odd multiple of $\frac{\pi}{2}$, the power is 1 as well, and $\fn{F}$ has a "
        r"valley where $\sin(\x)$ is positive, and a hill where $\sin(\x)$ is negative.",
        r"The function was published to test minimizers, with each variable between 0 and $\pi$. On that interval, "
        r"$\fn{F}$ is 0 at both ends and negative between them, so without a level it would have no sign change.",
        r"For a large $\param{m}$, $\fn{F}$ is so close to 0 between the valleys and hills that $f$ is exactly "
        r"$\param{d}$ there in float64.",
        r"$\fn{F}$ raises a sine to the power $2 \param{m}$, which multiplies the relative rounding error of that sine "
        r"by $2 \param{m}$. For a large $\param{m}$, this error would leave few correct digits next to the center of a "
        r"valley, where the sine is close to 1 or -1.",
        offset_from_root_note(r"\tmp{v}", root_name="the center of the first valley"),
        r"In the recipe whose interval holds many valleys, $\param{m}$ goes no higher than $2^{14}$, because far from "
        r"0, the valleys of a much larger $\param{m}$ would be narrower than the rounding error of "
        r"$\frac{(\x - \c)^2}{\pi}$ in float64.",
        r"Next to the center of a valley or a hill, the power is computed as $$(1 - s)^{\param{m}} = "
        r"e^{\param{m} \ln(1 - s)}$$ with $$s = \cos^2\left(\frac{(\x - \c)^2}{\pi}\right) = \sin^2\left(\frac{\Delta "
        r"(2 \tmp{v} + \Delta)}{\pi}\right).$$ Further from the center, where $s \ge \frac{1}{2}$, the power is "
        r"computed directly from the sine.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
