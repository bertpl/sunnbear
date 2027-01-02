"""This formula is the line ``u = x - c`` times a factor with pairs of notches, which lie ever closer to the root."""

import math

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
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS

# The time of an evaluation of `LineWithNotches` grows with its number of notches. At this highest ``n``, the innermost
# pair already lies far closer to the root than any x-value that a solver evaluates.
_HIGHEST_N = 50.0


class LineWithNotchesParamConditions(ParamConditionsEnum):
    """`LineWithNotchesParamConditions` holds the conditions on the parameters of `LineWithNotches`."""

    N_IS_INTEGER_IN_RANGE = (
        r"$\param{n}$ is an integer from 1 to 50, because the time of an evaluation grows with $\param{n}$"
    )
    EPS_IS_BETWEEN_0_AND_1 = r"$0 < \param{eps} < 1$"
    D_IS_IN_RANGE = r"$0 < \param{d} \le 1$, where 1 is the distance from the root to both bounds at $\c = 0$"
    FUNCTION_IS_NONZERO_IN_INNERMOST_NOTCHES = (
        r"$|f| \ge 2^{-1000}$ in the middle of the innermost notches, where $|f|$ is smallest, so that $f$ does not "
        "underflow there"
    )


class LineWithNotches(Formula):
    """`LineWithNotches` is ``u`` times ``n`` factors ``1 - (1 - eps)*(2*t_i/(1 + t_i^2))^2``, on ``[-1, 1]``.

    Here ``u = x - c`` and ``t_i = 4^i*u/d``, for ``i`` from 0 to ``n - 1``. Each factor gives a pair of notches, 1 on
    each side of the root, in which f comes close to 0 without crossing it:

    - in the middle of a notch, at the distance ``d/4^i`` from the root, the factor is ``eps``;
    - far from the notch, on both sides of it, the factor is nearly 1.

    f is nearly a line farther from the root than the outermost pair of notches, and also closer to the root than the
    innermost pair. The factors are positive, so f changes sign only at its root.

    The ratio 4 between the distances of 2 neighboring pairs is fixed, because a parameter for it would only spread the
    same notches differently.

    ``c`` shifts x, so the root lies at ``x = c``, and the notches move with it.
    """

    number = (3, 1, 6, 5)
    name = "Line with notches"
    stable_id = "w01yenp9"
    param_names = ("n", "eps", "d")
    param_conditions = (LineWithNotchesParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, eps: float, d: float) -> float:
        """Evaluate the line times the factors of its notches, without cancellation in a notch."""
        u = x - c
        distance_to_root = abs(u)
        value = u
        for i in range(int(n)):
            notch_distance_to_root = d * 4.0**-i
            # A factor has the same value for abs(t_i) and for 1/abs(t_i), so t is the smaller of these 2 values. It is
            # at most 1, so its square can't overflow.
            smaller_distance = min(distance_to_root, notch_distance_to_root)
            larger_distance = max(distance_to_root, notch_distance_to_root)
            t = smaller_distance / larger_distance
            # r is (1 - t^2)/(1 + t^2). Its part 1 - t is computed from the 2 distances, because rounding t first would
            # lose digits of 1 - t in the middle of a notch, where t is close to 1.
            r = ((larger_distance - smaller_distance) / larger_distance) * (1.0 + t) / (1.0 + t * t)
            s = 2.0 * t / (1.0 + t * t)
            # r^2 + s^2 is 1, so the factor 1 - (1 - eps)*s^2 equals r^2 + eps*s^2, a sum of 2 terms that can't cancel.
            value *= r * r + eps * s * s
        return value

    def interval_bounds(self, n: float, eps: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 1 with a few notches, 1 with many shallow notches, and 1 with many deep notches.

        - ``n`` stops at 20, where the innermost notches are about as close to the root as the closest x-values that a
          solver evaluates.
        - ``eps`` stops at 2^-200, where the difficulty levels off.
        - ``d`` stops at 2^-5, because at a larger ``d``, fewer notches lie close to the root, so the root is less
          irregular.
        """
        d_axis = ParamAxis("d", -15.0, -5.0, 0.5, ParamNotation.POW2)
        many_notches_axis = ParamAxis("n", 7.0, 20.0, 1.0)
        return (
            ParamProductGrid(
                axes=(ParamAxis("n", 1.0, 6.0, 1.0), ParamAxis("eps", -30.0, -1.0, 1.0, ParamNotation.POW2), d_axis),
                n_tuples=60,
                summary=(
                    "Only a few notches, from shallow to deep, which give the easiest test problems of this formula."
                ),
            ),
            ParamProductGrid(
                axes=(many_notches_axis, ParamAxis("eps", -10.0, -1.0, 0.5, ParamNotation.POW2), d_axis),
                n_tuples=100,
                summary=(
                    "Many shallow notches. At the largest number of notches, the innermost ones lie about as close to "
                    "the root as the closest x-values that a solver evaluates. Deeper notches are harder."
                ),
            ),
            ParamProductGrid(
                axes=(many_notches_axis, ParamAxis("eps", -200.0, -10.0, 5.0, ParamNotation.POW2), d_axis),
                n_tuples=90,
                summary=(
                    "Many deep notches, in which the function nearly touches 0. Even deeper notches would make the "
                    "test problems only slightly harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, eps: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LineWithNotchesParamConditions
        if not (1.0 <= n <= _HIGHEST_N and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not 0.0 < eps < 1.0:
            return ParamTupleValidity.new_invalid(conditions.EPS_IS_BETWEEN_0_AND_1)
        elif not 0.0 < d <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)

        x_of_innermost_notch = d * 4.0 ** (1.0 - n)
        if x_of_innermost_notch < LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            # ``abs(f)`` is at most the distance to the root, which is this x at ``c = 0``, so it is too small here as
            # well. This check comes first, because the distance may have underflowed to 0, and `parametrized_fun` would
            # then divide by 0.
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_IN_INNERMOST_NOTCHES)
        elif not self.parametrized_fun(x_of_innermost_notch, 0.0, n, eps, d) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_IN_INNERMOST_NOTCHES)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # in the middle of a notch, its factor is eps; at 4 times that distance, it is 1 - (1 - eps)*(8/17)^2
        FormulaTestCase.value(params={"n": 1.0, "eps": 0.5, "d": 0.25}, x=0.25, c=0.0, expected=0.125, rtol=1e-14),
        FormulaTestCase.value(params={"n": 1.0, "eps": 0.5, "d": 0.25}, x=-0.25, c=0.0, expected=-0.125, rtol=1e-14),
        FormulaTestCase.value(
            params={"n": 1.0, "eps": 0.5, "d": 0.25}, x=1.0, c=0.0, expected=1.0 - 32.0 / 289.0, rtol=1e-14
        ),
        # with 2 pairs, x = 1/4 lies in a notch of the outer pair, 4 times as far from the root as the inner pair
        FormulaTestCase.value(
            params={"n": 2.0, "eps": 0.5, "d": 0.25},
            x=0.25,
            c=0.0,
            expected=0.125 * (1.0 - 32.0 / 289.0),
            rtol=1e-14,
        ),
        # eps is far smaller than the rounding error of 1
        FormulaTestCase.value(
            params={"n": 1.0, "eps": 2.0**-200, "d": 0.25}, x=0.25, c=0.0, expected=2.0**-202, rtol=1e-14, atol=0.0
        ),
        FormulaTestCase.value(  # c moves the root and the notches
            params={"n": 1.0, "eps": 0.5, "d": 0.25}, x=0.75, c=0.5, expected=0.125, rtol=1e-14
        ),
        FormulaTestCase.value(params={"n": 1.0, "eps": 0.5, "d": 0.25}, x=0.5, c=0.5, expected=0.0),  # x is the root
        FormulaTestCase.invalid(params={"n": 0.0, "eps": 0.5, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.5, "eps": 0.5, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 51.0, "eps": 0.5, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "eps": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "eps": 1.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "eps": 0.5, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "eps": 0.5, "d": 2.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "eps": 2.0**-1000, "d": 0.5}),  # |f| is too small in the notch
        FormulaTestCase.invalid(params={"n": 1.0, "eps": 0.5, "d": 2.0**-1001}),  # the notch lies too close to the root
        FormulaTestCase.interval_bounds(params={"n": 3.0, "eps": 0.5, "d": 0.5}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LineWithNotchesPresentation(FormulaPresentation, formula=LineWithNotches):
    """This class declares what a reader sees of `LineWithNotches`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning="The number of pairs of notches. Each pair has 1 notch on each side of the root.",
        ),
        ParamPresentation(
            "eps",
            latex_symbol=r"\varepsilon",
            meaning="The factor by which a notch scales the line in its middle. A smaller one gives a deeper notch.",
        ),
        ParamPresentation(
            "d", latex_symbol="d", meaning="The distance from the root to the middle of the outermost pair of notches."
        ),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{t}_i", r"\frac{4^i \tmp{u}}{\param{d}}"),
    )
    expression = (
        r"\tmp{u} \prod_{i=0}^{\param{n} - 1} "
        r"\left(1 - (1 - \param{eps}) \left(\frac{2 \tmp{t}_i}{1 + \tmp{t}_i^2}\right)^2\right)"
    )
    interval = "[-1, 1]"
    summary = (
        "A line with pairs of notches, in which the function comes close to 0 without crossing it. Each pair lies 4 "
        "times as close to the root as the one before."
    )
    notes = (
        r"Every factor is positive, so $f$ changes sign only at its root $\x = \c$.",
        "The function is nearly a line farther from the root than the outermost pair of notches, and also closer to "
        "the root than the innermost pair.",
        r"The formula computes each factor as $$\left(\frac{1 - \tmp{t}_i^2}{1 + \tmp{t}_i^2}\right)^2 + \param{eps} "
        r"\left(\frac{2 \tmp{t}_i}{1 + \tmp{t}_i^2}\right)^2,$$ which keeps full precision in a deep notch.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
