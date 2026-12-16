"""This formula is the line ``x - c``, scaled by a pseudo-random factor and shifted by pseudo-random noise."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import uniform_noise

# The random factor ``exp(w1*(uniform_noise(x) - 1/2))`` that scales the line lies within ``exp(-w1/2)`` and
# ``exp(w1/2)``. Up to this ``w1``, the ratio of 2 values of the factor stays within float64's range, so a solver that
# divides 2 function values neither underflows nor overflows.
_HIGHEST_W1 = 600.0


class LineWithNoise(Formula):
    """`LineWithNoise` is ``(x - c)*exp(w1*n(x)) + w2*n(-x)``, with ``n(t) = uniform_noise(t) - 1/2``, on ``[-1, 1]``.

    ``n`` gives every float its own fixed pseudo-random value in [-1/2, 1/2), so ``n(x)`` and ``n(-x)`` are unrelated,
    and f returns the same value each time that a solver evaluates it at the same x.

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
    param_names = ("w1", "w2")

    @staticmethod
    def parametrized_fun(x: float, c: float, w1: float, w2: float) -> float:
        """Evaluate the line times its random factor, plus the additive noise."""
        return (x - c) * math.exp(w1 * (uniform_noise(x) - 0.5)) + w2 * (uniform_noise(-x) - 0.5)

    def interval_bounds(self, w1: float, w2: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 1 for each kind of noise alone, and 1 for both together."""
        w2_axis = ParamAxis("w2", -10.0, 0.0, 0.1, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(ParamAxis("w1", -10.0, 2.0, 0.1, ParamNotation.POW10), ParamAxis("w2", 0.0, 0.0, 1.0)),
                summary=(
                    r"Multiplicative noise only, very weak to very strong: $\param{w1}$ from $10^{-10}$ to $10^2$, at "
                    r"$\param{w2} = 0$. At $\param{w1} = 10^{-10}$, the function is almost too close to a straight "
                    r"line to be a valid test problem; above $\param{w1} = 10^2$, the test problems hardly get harder."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("w1", 0.0, 0.0, 1.0), w2_axis),
                summary=(
                    r"Additive noise only, very weak to strong: $\param{w2}$ from $10^{-10}$ to 1, at "
                    r"$\param{w1} = 0$. At $\param{w2} = 10^{-10}$, the function is almost too close to a straight "
                    "line to be a valid test problem."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("w1", -6.0, 2.0, 0.1, ParamNotation.POW10), w2_axis),
                n_tuples=200,
                summary=(
                    r"Both kinds of noise: $\param{w1}$ from $10^{-6}$ to $10^2$, and $\param{w2}$ from $10^{-10}$ "
                    "to 1."
                ),
            ),
        )

    def is_param_tuple_valid(self, w1: float, w2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return 0.0 <= w1 <= _HIGHEST_W1 and w2 >= 0.0 and w1 + w2 > 0.0

    test_cases = (
        FormulaTestCase.value(
            params={"w1": 3.0, "w2": 0.0}, x=0.75, c=0.0, expected=0.75 * math.exp(3.0 * (uniform_noise(0.75) - 0.5))
        ),
        FormulaTestCase.value(
            params={"w1": 0.0, "w2": 0.5}, x=0.75, c=0.0, expected=0.75 + 0.5 * (uniform_noise(-0.75) - 0.5)
        ),
        # c shifts the line, and leaves both kinds of noise in place
        FormulaTestCase.value(
            params={"w1": 3.0, "w2": 0.5},
            x=0.75,
            c=0.25,
            expected=0.5 * math.exp(3.0 * (uniform_noise(0.75) - 0.5)) + 0.5 * (uniform_noise(-0.75) - 0.5),
        ),
        FormulaTestCase.value(params={"w1": 3.0, "w2": 0.0}, x=0.25, c=0.25, expected=0.0),  # x is the root
        FormulaTestCase.invalid(params={"w1": -1.0, "w2": 1.0}),
        FormulaTestCase.invalid(params={"w1": 700.0, "w2": 0.0}),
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
            meaning="The strength of the additive noise, which is the width of the noise's range.",
        ),
    )
    expression = (
        r"(\x - \c) \exp\left(\param{w1} \left(\uniformnoise{\x} - \frac{1}{2}\right)\right) "
        r"+ \param{w2} \left(\uniformnoise{-\x} - \frac{1}{2}\right)"
    )
    interval = "[-1, 1]"
    summary = (
        "A straight line with 2 kinds of noise: multiplicative noise, which scales the line by a random positive "
        "factor, and additive noise, which shifts the line up or down by a random amount."
    )
    notes = (
        r"Without additive noise, at $\param{w2} = 0$, $f$ changes sign only at its root $\x = \c$. Additive noise "
        r"makes $f$ change sign many times around $\x = \c$.",
        r"At a small $\param{w1}$, the random factor is about "
        r"$1 + \param{w1} \left(\uniformnoise{\x} - \frac{1}{2}\right)$. The exponential keeps the factor positive at "
        r"a large $\param{w1}$ too, where the factor spans many orders of magnitude.",
    )
    param_conditions = (
        r"$0 \le \param{w1} \le 600$, so that the ratio of 2 function values neither underflows nor overflows",
        r"$\param{w2} \ge 0$",
        r"$\param{w1}$ and $\param{w2}$ are not both 0, because $f$ is then a straight line",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the line along the x-axis, and leaves the noise in place.")
