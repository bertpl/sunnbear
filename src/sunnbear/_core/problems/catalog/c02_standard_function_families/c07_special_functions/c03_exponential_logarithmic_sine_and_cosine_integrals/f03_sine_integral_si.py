"""This formula is the sine integral Si minus a level, ``Si(x - c) - (pi/2 + d)``, on an interval up to a crest."""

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
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import sine_integral_minus_half_pi


class SineIntegralSiParamConditions(ParamConditionsEnum):
    """`SineIntegralSiParamConditions` holds the conditions on the parameters of `SineIntegralSi`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    LEVEL_LIES_ABOVE_VALUE_AT_LOWER_BOUND = (
        r"$\param{d} > -\frac{\pi}{2}$, so that the level lies above $\operatorname{Si}(0) = 0$, the value at the "
        "lower bound"
    )
    LAST_CREST_LIES_ABOVE_LEVEL = (
        r"$\frac{\pi}{2} + \param{d} < \operatorname{Si}((2 \param{n} - 1) \pi)$, so that the last crest lies above "
        "the level"
    )


class SineIntegralSi(Formula):
    """`SineIntegralSi` is ``Si(x - c) - (pi/2 + d)`` on ``[0, (2*n - 1)*pi]``, up to the ``n``-th crest of ``Si``.

    ``Si(x)`` is the integral of ``sin(t)/t`` over ``t`` from 0 to ``x``.

    ``Si`` rises from 0 to its 1st and highest crest, about 1.85 at ``x = pi``, and then oscillates about its limit
    ``pi/2`` in waves whose height shrinks as ``1/x``. Its crests lie at the odd multiples of ``pi``, and its troughs at
    the even ones.

    - ``n`` is the number of crests in the interval, an integer of at least 1. The last crest is the upper bound.
    - ``d`` sets the level ``pi/2 + d`` that the formula subtracts from ``Si``: it is the level's distance above
      ``pi/2``, negative for a level below it. The level lies above 0, the value at the lower bound, and below the last
      crest. The level decides how many of the waves cross it:

      - at a level of ``pi/2`` or above, every wave in the interval crosses it, so the interval holds ``2*n - 1`` roots;
      - below ``pi/2``, only the 1st rise and the waves whose troughs lie below the level cross it.

    ``c`` shifts x, so every root moves by ``c``.

    `sine_integral_minus_half_pi` computes ``Si - pi/2`` without cancellation, so that the formula keeps its accuracy
    for a level close to ``pi/2``, also at ``d = 0``.

    For a level far below ``pi/2``, the root lies close to 0, where the floats of x lie closer together than those next
    to ``d``. A step to the next float of x then changes ``Si - pi/2`` by less than its rounding error.

    The formula is therefore exactly 0 at several floats around such a root. These floats span less than 1e-15, far less
    than a solver's accuracy.

    References:
        - NIST Digital Library of Mathematical Functions, §6.2 for the definition. https://dlmf.nist.gov/6.2
    """

    number = (2, 7, 3, 3)
    name = "Sine integral Si"
    stable_id = "or4sehpq"
    param_names = ("n", "d")
    param_conditions = (SineIntegralSiParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float) -> float:
        """Evaluate ``Si(x - c) - (pi/2 + d)`` as ``(Si(x - c) - pi/2) - d``."""
        return sine_integral_minus_half_pi(x - c) - d

    def interval_bounds(self, n: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, (2*n - 1)*pi]``."""
        return (0.0, (2.0 * n - 1.0) * math.pi)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a level below the limit ``pi/2``, the limit itself, and a level just above it.

        - Below the limit: ``d`` from -1.5 to -0.1, and ``n`` from 1 to 2^30.
        - The limit: ``d = 0``, and ``n`` from 1 to 2^30.
        - Just above the limit: ``d`` from 2^-20 to 1/4, and ``n`` from 1 to 2^20. `check_param_tuple_validity` drops
          the tuples whose last crest lies below the level.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -1.5, -0.1, 0.1),
                ),
                n_tuples=170,
                summary=(
                    "The level lies below the function's limit, so the root lies on the first rise or among the first "
                    "waves. Wider intervals are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                ),
                summary="The level is the function's limit, so every wave crosses it.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -20.0, -2.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=180,
                summary=(
                    "The level lies just above the function's limit, so only the function's first waves cross the "
                    "level, and the interval ends at one of those waves."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SineIntegralSiParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)
        elif not d > -0.5 * math.pi:
            return ParamTupleValidity.new_invalid(conditions.LEVEL_LIES_ABOVE_VALUE_AT_LOWER_BOUND)

        _, x_last_crest = self.interval_bounds(n, d)
        if not d < sine_integral_minus_half_pi(x_last_crest):
            return ParamTupleValidity.new_invalid(conditions.LAST_CREST_LIES_ABOVE_LEVEL)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0, "d": -0.5}, x=0.0, c=0.0, expected=0.5 - 0.5 * math.pi, rtol=1e-15),
        # Si(pi) = 1.851937051982466
        FormulaTestCase.value(params={"n": 2.0, "d": -0.5}, x=math.pi, c=0.0, expected=0.7811407251875696, rtol=1e-14),
        FormulaTestCase.value(
            params={"n": 2.0, "d": 0.0}, x=2.0 * math.pi, c=0.0, expected=-0.15264475066226817, rtol=1e-14
        ),
        # c = 0.5 shifts x: the value at 1.5 is Si(1) - pi/2
        FormulaTestCase.value(params={"n": 2.0, "d": 0.0}, x=1.5, c=0.5, expected=-0.6247132564277136, rtol=1e-14),
        FormulaTestCase.invalid(params={"n": 0.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": -1.75}),  # the level below Si(0) = 0
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.5}),  # the level above every crest
        FormulaTestCase.invalid(params={"n": 2.0, "d": 0.125}),  # the level between the 1st and the 2nd crest
        FormulaTestCase.interval_bounds(params={"n": 2.0, "d": 0.0}, expected=(0.0, 3.0 * math.pi)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SineIntegralSiPresentation(FormulaPresentation, formula=SineIntegralSi):
    """This class declares what a reader sees of `SineIntegralSi`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning="The number of crests in the interval. The last crest is the upper bound.",
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The distance of the level above $\frac{\pi}{2}$, the limit of $\operatorname{Si}(\x)$ for a "
            r"large $\x$.",
        ),
    )
    expression = r"\operatorname{Si}(\x - \c) - \left(\frac{\pi}{2} + \param{d}\right)"
    interval = r"[0, (2 \param{n} - 1) \pi]"
    summary = (
        "The sine integral Si minus a level. The function rises to its first and highest crest, and then oscillates "
        "about its limit in waves that get ever lower. The interval holds from 1 to very many roots."
    )
    notes = (
        r"$\operatorname{Si}(\x)$ is the sine integral: the integral of $\frac{\sin(t)}{t}$ from 0 to $\x$.",
        every_root_moves_by_c_note(),
        r"For $\param{d} \ge 0$, every wave in the interval crosses the level, so the interval holds $2 \param{n} - 1$ "
        r"roots at $\c = 0$.",
        r"The formula computes $\operatorname{Si}(\x) - \frac{\pi}{2}$ directly, without first computing "
        r"$\operatorname{Si}(\x)$, so that it keeps full precision for a level close to the limit $\frac{\pi}{2}$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
