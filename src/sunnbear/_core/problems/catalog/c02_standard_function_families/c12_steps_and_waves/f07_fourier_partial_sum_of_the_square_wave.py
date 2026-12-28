"""This formula is the square wave's Fourier partial sum of ``n`` terms, a smooth step that overshoots and ripples."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class SquareWaveFourierPartialSumParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `SquareWaveFourierPartialSum`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    D_IS_NOT_NEGATIVE_AND_BELOW_VALUE_AT_UPPER_BOUND = (
        r"$0 \le \param{d} < \frac{4}{\pi} \sum_{k=0}^{\param{n} - 1} \frac{(-1)^k}{2 k + 1}$, the sum at "
        r"$\x - \c = \frac{1}{2}$, so that the root lies inside the interval"
    )


class SquareWaveFourierPartialSum(Formula):
    """`SquareWaveFourierPartialSum` is ``S_n(x - c) - d`` on ``[-1/2, 1/2]``.

    ``S_n(u) = (4/pi)*sum(k = 0 … n-1) sin((2*k + 1)*pi*u)/(2*k + 1)`` is the Fourier series of the square wave
    ``sign(sin(pi*u))`` cut off after ``n`` terms.

    The slope of ``S_n`` at the root at 0 is ``4*n``; next to the square
    wave's jump at 0, ``S_n`` overshoots 1 by about 9 % of that jump, to about 1.18, and then ripples about 1 (the Gibbs
    phenomenon). On ``(0, 1)`` every partial sum is positive.

    - ``n`` is an integer of at least 1, the number of terms. Each evaluation sums them, so its cost grows with ``n``.
    - ``d`` is the level, at least 0. At ``d = 0`` the root lies at 0, an inflection point. A larger ``d`` moves the
      root up the steep part toward the overshoot; from ``n = 3`` on, a level above about 0.9 also crosses the ripples
      beside the overshoot, so the interval holds several roots there.

    A pair of ``n`` and ``d`` is valid only when ``d`` lies below ``S_n(1/2)``, the value at the upper bound at
    ``c = 0``, which differs from 1 by about ``1/(pi*n)``.

    ``c`` shifts x, so the root at ``d = 0`` lies at ``x = c``.
    """

    number = (2, 12, 7)
    name = "Fourier partial sum of the square wave"
    stable_id = "vtqsx9kq"
    param_names = ("n", "d")
    param_conditions = (SquareWaveFourierPartialSumParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float) -> float:
        """Evaluate ``S_n(x - c) - d``."""
        pi_u = math.pi * (x - c)
        total = 0.0
        for k in range(int(n)):
            m = 2 * k + 1
            total += math.sin(m * pi_u) / m
        return (4.0 / math.pi) * total - d

    def interval_bounds(self, n: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-1/2, 1/2]``."""
        return (-0.5, 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: the sweep of ``n`` at ``d = 0``, and a spread subset of the pairs of ``n`` and ``d``.

        - The sweep of ``n``: from 1 to 2^12, at ``d = 0``, where f is the partial sum itself and the root lies at its
          inflection point, the center of the step. Each evaluation sums ``n`` terms, so the sweep ends where an
          evaluation costs 2^12 sines.
        - The subset: 165 pairs of ``n`` on the grid of the sweep of ``n`` and ``d`` from 0.01 to 1.2, so that the
          subset holds roots on the steep part, above its center, at every number of terms, and, from ``n = 3`` on,
          roots next to the overshoot and among the ripples.

          - ``d`` starts at 0.01 because ``d = 0`` is the sweep of ``n``, and ends at 1.2, below ``S_1(1/2) = 4/pi``,
            the largest value that any ``S_n`` takes at the upper bound 1/2.
          - ``S_n(1/2)`` lies close to 1 for every ``n`` but the smallest, and a pair whose ``d`` exceeds ``S_n(1/2)``
            has no root, so `check_param_tuple_validity` drops about 17 % of the subset's pairs.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 12.0, 0.1, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                ),
                summary=(
                    "The root lies at the center of the step. The function ranges from a plain sine to a very steep "
                    "step with ripples beside it, and steeper steps are harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 12.0, 0.1, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", 0.01, 1.2, 0.01),
                ),
                n_tuples=165,
                summary=(
                    "The root lies anywhere from just above the center of the step to next to the overshoot, where the "
                    "ripples can add more roots. Steeper steps are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SquareWaveFourierPartialSumParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.invalid(conditions.N_IS_POSITIVE_INTEGER)

        value_at_upper_bound = (4.0 / math.pi) * sum((-1.0) ** k / (2 * k + 1) for k in range(int(n)))
        if not 0.0 <= d < value_at_upper_bound:
            return ParamTupleValidity.invalid(conditions.D_IS_NOT_NEGATIVE_AND_BELOW_VALUE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 4.0, "d": 0.0}, x=0.0, c=0.0, expected=0.0),  # the root at 0
        FormulaTestCase.value(params={"n": 1.0, "d": 0.0}, x=0.5, c=0.0, expected=4.0 / math.pi),  # 1 term
        FormulaTestCase.value(
            params={"n": 2.0, "d": 0.5},
            x=0.25,
            c=0.0,
            expected=(4.0 / math.pi) * (math.sin(0.25 * math.pi) + math.sin(0.75 * math.pi) / 3.0) - 0.5,
        ),
        FormulaTestCase.value(params={"n": 4.0, "d": 0.0}, x=0.3, c=0.3, expected=0.0),  # c moves the root to x = c
        FormulaTestCase.invalid(params={"n": 0.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 4.0, "d": -0.1}),
        FormulaTestCase.invalid(params={"n": 2.0, "d": 0.9}),  # the sum at 1/2 is (4/pi)*(2/3), about 0.85
        FormulaTestCase.interval_bounds(params={"n": 4.0, "d": 0.0}, expected=(-0.5, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SquareWaveFourierPartialSumPresentation(FormulaPresentation, formula=SquareWaveFourierPartialSum):
    """This class declares what a reader sees of `SquareWaveFourierPartialSum`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of terms of the Fourier series."),
        ParamPresentation("d", latex_symbol="d", meaning=r"The level, between the square wave's plateaus $-1$ and 1."),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{4}{\pi} \sum_{k=0}^{\param{n} - 1} \frac{\sin((2 k + 1) \pi \tmp{u})}{2 k + 1} - \param{d}"
    interval = r"\left[-\frac{1}{2}, \frac{1}{2}\right]"
    summary = (
        "A Fourier partial sum of the square wave, a smooth step that overshoots its upper plateau and ripples "
        "beside it, with 1 root in the steep part or, for a level close to 1, several next to the overshoot."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
