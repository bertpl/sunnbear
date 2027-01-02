"""This formula is the line ``x - c``, scaled by a positive factor that rises and falls periodically in x."""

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
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE


class LineWithRipplesParamConditions(ParamConditionsEnum):
    """`LineWithRipplesParamConditions` holds the conditions on the parameters of `LineWithRipples`."""

    W_IS_POSITIVE = r"$\param{w} > 0$"
    FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"$|f| \le 2 e^{\param{w}} \le 10^{150}$, so that $f$ stays far from overflow for every $\c$ of the benchmark"
    )
    S_IS_POSITIVE = r"$\param{s} > 0$"


class LineWithRipples(Formula):
    """`LineWithRipples` is ``(x - c)*exp(w*sin(s*x))`` on ``[-1, 1]``.

    ``w`` is the strength of the ripples, and ``s`` their frequency:

    - at a tiny ``w``, f is almost a straight line;
    - f is non-monotonic where the ripples change its value faster than the line does, which takes a large enough
      ``w*s``;
    - at a large ``s``, 2 successive x-values of a solver lie many periods of the ripples apart, so the ripples look
      like noise to the solver.

    The factor is always positive, so f changes sign only at its root ``x = c``.

    Next to the root, at distances far below ``1/s``, the factor is almost constant, so f is almost a straight line.
    `LogPeriodicSwings` also scales a line by the exponential of a wave, but its swings get faster toward the root, so
    that formula looks the same at every scale.

    ``c`` shifts the line along x. The ripples depend on x and not on ``x - c``, so ``c`` leaves them in place.

    The benchmark samples ``c`` only from a range in which the value of f at each bound keeps at least a fixed fraction
    of the magnitude that it has at ``c = 0``.

    If the ripples moved with ``c``, the values of f at the bounds would swing by up to a factor ``exp(2*w)`` as ``c``
    changes, and strong, fast ripples would leave only a tiny range of ``c`` that keeps this fraction.
    """

    number = (3, 2, 4, 1)
    name = "Line with ripples"
    stable_id = "wp1o40m2"
    param_names = ("w", "s")
    param_conditions = (LineWithRipplesParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float, s: float) -> float:
        """Evaluate the line times its periodic factor."""
        return (x - c) * math.exp(w * math.sin(s * x))

    def interval_bounds(self, w: float, s: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 1 each for very weak, weak and strong ripples.

        Each recipe sweeps ``s`` from less than 1 period of the ripples on the interval to very many. ``w`` starts at
        10^-10, where f is almost too close to a straight line to be a valid test problem, and stops at 10^2, because at
        a larger ``w`` the test problems hardly get harder.
        """
        s_axis = ParamAxis("s", 0.0, 12.0, 0.2, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(ParamAxis("w", -10.0, -7.0, 0.05, ParamNotation.POW10), s_axis),
                n_tuples=160,
                summary=(
                    "Almost exactly a straight line, with extremely weak ripples, which gives the easiest test "
                    "problems of this formula."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("w", -7.0, 0.0, 0.1, ParamNotation.POW10), s_axis),
                n_tuples=120,
                summary=(
                    "Very weak to moderate ripples, from a low frequency to one so high that they look like noise. "
                    "Stronger ripples are harder, and the stronger they are, the more their frequency matters."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("w", 0.0, 2.0, 0.1, ParamNotation.POW10), s_axis),
                n_tuples=150,
                summary=(
                    "Moderate to extremely strong ripples, which change the function's size by up to many orders of "
                    "magnitude. Both stronger and faster ripples are harder, until the difficulty levels off."
                ),
            ),
        )

    def check_param_tuple_validity(self, w: float, s: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LineWithRipplesParamConditions
        if not w > 0.0:
            return ParamTupleValidity.new_invalid(conditions.W_IS_POSITIVE)
        elif not s > 0.0:
            return ParamTupleValidity.new_invalid(conditions.S_IS_POSITIVE)

        # ``abs(f)`` is largest inside the interval, where the search for the c-range does not check it. The exponent
        # is capped so that the power does not overflow; at the cap, the power already exceeds the limit.
        if not 2.0 * math.exp(min(w, 700.0)) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # the sine is 1, 0 and -1 at these 3 values of x
        FormulaTestCase.value(params={"w": 2.0, "s": math.pi}, x=0.5, c=0.0, expected=0.5 * math.exp(2.0), rtol=1e-14),
        FormulaTestCase.value(params={"w": 2.0, "s": math.pi}, x=1.0, c=0.0, expected=1.0, rtol=1e-14),
        FormulaTestCase.value(
            params={"w": 2.0, "s": math.pi}, x=-0.5, c=0.0, expected=-0.5 * math.exp(-2.0), rtol=1e-14
        ),
        # c shifts the line, and leaves the ripples in place
        FormulaTestCase.value(
            params={"w": 2.0, "s": math.pi}, x=0.5, c=0.25, expected=0.25 * math.exp(2.0), rtol=1e-14
        ),
        FormulaTestCase.value(params={"w": 2.0, "s": math.pi}, x=0.25, c=0.25, expected=0.0),  # x is the root
        FormulaTestCase.invalid(params={"w": 0.0, "s": 1.0}),
        FormulaTestCase.invalid(params={"w": 400.0, "s": 1.0}),
        FormulaTestCase.invalid(params={"w": 1.0, "s": 0.0}),
        FormulaTestCase.interval_bounds(params={"w": 2.0, "s": 10.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LineWithRipplesPresentation(FormulaPresentation, formula=LineWithRipples):
    """This class declares what a reader sees of `LineWithRipples`."""

    param_presentations = (
        ParamPresentation("w", latex_symbol="w", meaning="The strength of the ripples."),
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=r"The frequency of the ripples: their period in $\x$ is $\frac{2 \pi}{\param{s}}$.",
        ),
    )
    expression = r"(\x - \c) \exp\left(\param{w} \sin(\param{s} \x)\right)"
    interval = "[-1, 1]"
    summary = (
        "A straight line times a positive factor that rises and falls periodically. Weak ripples leave the function "
        "almost straight, and strong ones make its size swing by many orders of magnitude."
    )
    notes = (
        r"The factor is always positive, so $f$ changes sign only at its root $\x = \c$.",
        r"Next to its root, $f$ is almost a straight line, because the factor hardly changes over distances far "
        r"below $\frac{1}{\param{s}}$.",
        'The formula "Log-periodic swings" also scales a line by the exponential of a wave, but its swings get faster '
        "toward the root, so that formula looks the same at every scale.",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the line along the x-axis, and leaves the ripples in place.")
