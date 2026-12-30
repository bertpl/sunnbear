"""This formula is the line ``x - c``, scaled by a pseudo-random factor and shifted by pseudo-random noise."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE, centered_uniform_noise


class LineWithNoiseParamConditions(ParamConditionsEnum):
    """`LineWithNoiseParamConditions` holds the conditions on the parameters of `LineWithNoise`."""

    W1_IS_NOT_NEGATIVE = r"$\param{w1} \ge 0$"
    W2_IS_NOT_NEGATIVE = r"$\param{w2} \ge 0$"
    FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"$|f| \le 2 e^{\param{w1}} + \param{w2} \le 10^{150}$, so that $f$ stays far from overflow for every $\c$ of "
        "the benchmark"
    )
    FUNCTION_IS_NO_STRAIGHT_LINE = r"$\param{w1}$ and $\param{w2}$ are not both 0, because $f$ is then a straight line"


class LineWithNoise(Formula):
    """`LineWithNoise` is ``(x - c)*exp(w1*n(x)) + w2*n(-x)``, with ``n`` = `centered_uniform_noise`, on ``[-1, 1]``.

    ``n`` gives every float its own fixed pseudo-random value in [-1, 1), so ``n(x)`` and ``n(-x)`` are unrelated, and f
    returns the same value each time that a solver evaluates it at the same x.

    ``w1`` is the strength of the multiplicative noise, which scales the line by a random factor:

    - at a small ``w1``, the factor is about ``1 + w1*n(x)``, so f is close to the line;
    - at a large ``w1``, the factor spans many orders of magnitude, so ``abs(f)`` says little about how far x is from
      the root.

    The factor is always positive, so at ``w2 = 0``, f changes sign only at its root ``x = c``.

    ``w2`` is the strength of the additive noise. The additive noise is larger than the line where ``abs(x - c)`` is
    small compared with ``w2``, so f changes sign many times around ``x = c``.

    ``c`` shifts the line along x. The noise depends on x and not on ``x - c``, so ``c`` leaves it in place.

    The benchmark samples ``c`` only from a range in which f keeps its signs at the bounds and a minimum share of its
    magnitude there. If the noise moved with ``c``, the values of f at the bounds would jump at random as ``c``
    changes, and strong noise would leave no such range.
    """

    number = (3, 2, 2, 2)
    name = "Line with noise"
    stable_id = "b18ubmgo"
    param_names = ("w1", "w2")
    param_conditions = (LineWithNoiseParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w1: float, w2: float) -> float:
        """Evaluate the line times its random factor, plus the additive noise."""
        return (x - c) * math.exp(w1 * centered_uniform_noise(x)) + w2 * centered_uniform_noise(-x)

    def interval_bounds(self, w1: float, w2: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 1 for each kind of noise alone, and 1 for both together.

        The sweeps of 1 kind of noise alone start at 10^-10, where f is almost too close to a straight line to be a
        valid test problem. ``w1`` stops at 10^2, because at a larger ``w1`` the test problems hardly get harder.
        """
        w2_axis = ParamAxis("w2", -10.0, 0.0, 0.1, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(ParamAxis("w1", -10.0, 2.0, 0.1, ParamNotation.POW10), ParamAxis("w2", 0.0, 0.0, 1.0)),
                summary=(
                    "Only multiplicative noise, from barely any to extremely strong. The weakest noise gives the "
                    "easiest test problems of this formula, and the strongest gives the hardest."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("w1", 0.0, 0.0, 1.0), w2_axis),
                summary=(
                    "Only additive noise, from barely any to as strong as the line itself. Stronger noise is harder, "
                    "but far less so than strong multiplicative noise."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("w1", -6.0, 2.0, 0.1, ParamNotation.POW10), w2_axis),
                n_tuples=200,
                summary=(
                    "Both kinds of noise together, in every mix of weak and strong. Additive noise makes strong "
                    "multiplicative noise much less difficult than it is alone."
                ),
            ),
        )

    def check_param_tuple_validity(self, w1: float, w2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LineWithNoiseParamConditions
        if not w1 >= 0.0:
            return ParamTupleValidity.new_invalid(conditions.W1_IS_NOT_NEGATIVE)
        elif not w2 >= 0.0:
            return ParamTupleValidity.new_invalid(conditions.W2_IS_NOT_NEGATIVE)
        elif not w1 + w2 > 0.0:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NO_STRAIGHT_LINE)

        # ``abs(f)`` is largest inside the interval, where the search for the c-range does not check it. The exponent
        # is capped so that the power does not overflow; at the cap, the power already exceeds the limit.
        if not 2.0 * math.exp(min(w1, 700.0)) + w2 <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"w1": 3.0, "w2": 0.0}, x=0.75, c=0.0, expected=0.75 * math.exp(3.0 * centered_uniform_noise(0.75))
        ),
        FormulaTestCase.value(
            params={"w1": 0.0, "w2": 0.5}, x=0.75, c=0.0, expected=0.75 + 0.5 * centered_uniform_noise(-0.75)
        ),
        # c shifts the line, and leaves both kinds of noise in place
        FormulaTestCase.value(
            params={"w1": 3.0, "w2": 0.5},
            x=0.75,
            c=0.25,
            expected=0.5 * math.exp(3.0 * centered_uniform_noise(0.75)) + 0.5 * centered_uniform_noise(-0.75),
        ),
        FormulaTestCase.value(params={"w1": 3.0, "w2": 0.0}, x=0.25, c=0.25, expected=0.0),  # x is the root
        FormulaTestCase.invalid(params={"w1": -1.0, "w2": 1.0}),
        FormulaTestCase.invalid(params={"w1": 400.0, "w2": 0.0}),
        FormulaTestCase.invalid(params={"w1": 1.0, "w2": -0.5}),
        FormulaTestCase.invalid(params={"w1": 0.0, "w2": 0.0}),
        FormulaTestCase.interval_bounds(params={"w1": 3.0, "w2": 0.5}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LineWithNoisePresentation(FormulaPresentation, formula=LineWithNoise):
    """This class declares what a reader sees of `LineWithNoise`."""

    param_presentations = (
        ParamPresentation(
            "w1", latex_symbol="w_1", meaning="The strength of the multiplicative noise, which scales the line."
        ),
        ParamPresentation(
            "w2",
            latex_symbol="w_2",
            meaning="The strength of the additive noise: the largest absolute value that the noise takes.",
        ),
    )
    expression = (
        r"(\x - \c) \exp\left(\param{w1} \centereduniformnoise{\x}\right) + \param{w2} \centereduniformnoise{-\x}"
    )
    interval = "[-1, 1]"
    summary = (
        "A straight line with 2 kinds of noise: multiplicative noise, which scales the line by a random positive "
        "factor, and additive noise, which shifts the line up or down by a random amount."
    )
    notes = (
        r"Without additive noise, at $\param{w2} = 0$, $f$ changes sign only at its root $\x = \c$. Additive noise "
        r"makes $f$ change sign many times around $\x = \c$.",
        r"At a small $\param{w1}$, the random factor is about $1 + \param{w1} \centereduniformnoise{\x}$. The "
        r"exponential keeps the factor positive at a large $\param{w1}$ too, where the factor spans many orders of "
        "magnitude.",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the line along the x-axis, and leaves the noise in place.")
