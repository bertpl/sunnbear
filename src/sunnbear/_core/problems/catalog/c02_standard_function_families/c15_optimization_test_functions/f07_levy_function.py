"""This formula is the Levy function in 1 dimension minus a level: a parabola with waves that get higher as it rises."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import offset_from_root


class LevyFunctionParamConditions(ParamConditionsEnum):
    """`LevyFunctionParamConditions` holds the conditions on the parameters of `LevyFunction`."""

    D_IS_POSITIVE = r"$\param{d} > 0$"
    B_IS_ABOVE_1 = r"$\param{b} > 1$"
    FUNCTION_IS_POSITIVE_AT_UPPER_BOUND = r"$f(\param{b}, 0) > 0$, so that $f$ changes sign on the interval"


class LevyFunction(Formula):
    """`LevyFunction` is ``F(x - c) - d`` on ``[1, b]``, with the Levy function ``F`` in 1 dimension.

    ``F(u) = sin(pi*w)^2 + (w - 1)^2*(1 + sin(2*pi*w)^2)`` with ``w = 1 + (u - 1)/4`` is a parabola with 2 kinds of
    waves on it: waves of height 1, and waves as high as the parabola itself. ``F`` is 0 at 1, its smooth minimum, and
    positive everywhere else.

    - ``d`` is the level, above 0. Below about ``d = 1``, f has 1 root. The waves grow with the distance from the
      minimum, so from about ``d = 8`` on, every level has at least 3 roots, and the number of roots tends to grow with
      the level.
    - ``b`` is the upper bound of the interval. A tuple is valid only when ``F(b)`` lies above ``d``.

    ``F`` is symmetric about its minimum, so the interval covers only 1 side of it.

    ``c`` shifts x, so the minimum lies at ``x = 1 + c``.

    References:
        - Laguna, M., & Martí, R. (2005). Experimental testing of advanced scatter search designs for global
          optimization of multimodal functions. Journal of Global Optimization 33(2), 235-255.
          https://doi.org/10.1007/s10898-004-1936-z
        - Surjanovic, S., & Bingham, D. Virtual Library of Simulation Experiments: Levy function, for the definition.
          https://www.sfu.ca/~ssurjano/levy.html
    """

    number = (2, 15, 7)
    name = "Levy function"
    stable_id = "qx6am4v9"
    param_names = ("d", "b")
    param_conditions = (LevyFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, b: float) -> float:
        """Evaluate ``F(x - c) - d`` from ``t = w - 1``, the offset from the minimum divided by 4."""
        t = 0.25 * offset_from_root(x, c, 1.0)
        # sin(pi*w)^2 equals sin(pi*t)^2, and sin(2*pi*w)^2 equals sin(2*pi*t)^2. Next to the minimum, rounding
        # w = 1 + t would lose digits of t.
        return math.sin(math.pi * t) ** 2 + t * t * (1.0 + math.sin(2.0 * math.pi * t) ** 2) - d

    def interval_bounds(self, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[1, b]``."""
        return (1.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: next to the minimum, between waves, and waves in a small part of the interval.

        - Next to the minimum: ``d`` from 2^-20 to 1/2, and ``b`` from 4 to 2^20.
        - Between waves: ``d`` from 1 to 6, and ``b`` from 5 to 25, so that the waves fill the interval.
        - Waves in a small part of the interval: ``d`` from 1 to 2^10, and ``b`` from 2^5 to 2^30.

        In the 3rd recipe, ``b`` stops where the difficulty peaks. In a wider interval, the solver's tolerance, a fixed
        fraction of the interval's width, is no longer small beside the waves, and the test problems get easier again.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 2.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=("The root lies close to the smooth minimum. The closer to it, the harder the test problems."),
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", 1.0, 6.0, 0.25), ParamAxis("b", 5.0, 25.0, 0.5)),
                n_tuples=50,
                summary="The interval holds a few waves on the parabola, and some of them cross the level.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 0.0, 10.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 5.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The waves that cross the level fill only a small part of the interval, and the parabola dominates "
                    "the rest. Wider intervals are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LevyFunctionParamConditions
        if not d > 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_POSITIVE)
        elif not b > 1.0:
            return ParamTupleValidity.new_invalid(conditions.B_IS_ABOVE_1)
        elif not self._has_opposite_signs_at_bounds(d, b):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_POSITIVE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.5, "b": 9.0}, x=1.0, c=0.0, expected=-0.5),  # the minimum
        FormulaTestCase.value(params={"d": 0.5, "b": 9.0}, x=2.0, c=0.0, expected=0.125),  # at w = 5/4, F is 5/8
        FormulaTestCase.value(params={"d": 0.5, "b": 9.0}, x=3.0, c=0.0, expected=0.75),  # at w = 3/2, F is 5/4
        FormulaTestCase.value(params={"d": 0.5, "b": 9.0}, x=9.0, c=0.0, expected=3.5),  # at w = 3, F is 4
        # c moves the minimum to x = 3, and F is symmetric about it
        FormulaTestCase.value(params={"d": 0.5, "b": 9.0}, x=1.0, c=2.0, expected=0.75),
        FormulaTestCase.invalid(params={"d": 0.0, "b": 9.0}),
        FormulaTestCase.invalid(params={"d": 0.5, "b": 1.0}),
        FormulaTestCase.invalid(params={"d": 5.0, "b": 9.0}),  # F(9) is 4
        FormulaTestCase.interval_bounds(params={"d": 0.5, "b": 9.0}, expected=(1.0, 9.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LevyFunctionPresentation(FormulaPresentation, formula=LevyFunction):
    """This class declares what a reader sees of `LevyFunction`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = (
        (r"\fn{w}(\x)", r"1 + \frac{\x - 1}{4}"),
        (
            r"\fn{F}(\x)",
            r"\sin^2(\pi \fn{w}(\x)) + (\fn{w}(\x) - 1)^2 \left(1 + \sin^2(2 \pi \fn{w}(\x))\right)",
        ),
    )
    expression = r"\fn{F}(\x - \c) - \param{d}"
    interval = r"[1, \param{b}]"
    summary = (
        "The Levy function minus a level: a parabola with waves that get higher with the distance from its smooth "
        "minimum. A low level has 1 root, close to the minimum."
    )
    notes = (
        every_root_moves_by_c_note(),
        r"The 2 sines are computed at $\fn{w}(\x) - 1$, not at $\fn{w}(\x)$; both give the same squares. Next to the "
        r"minimum, rounding $\fn{w}(\x)$ would lose digits of the distance to that minimum, so at a low level the "
        r"function would be less precise.",
        r"The function was published to test minimizers. Its lowest value is 0, so without a level it would have no "
        r"sign change.",
        r"At $\c = 0$, the minimum lies at $\x = 1$. The function is the same on both sides of its minimum, so the "
        r"interval covers only 1 side.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
