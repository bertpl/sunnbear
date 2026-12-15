"""This formula is the line ``g = x - c`` times a factor that swings up and down periodically in ``ln(abs(g))``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

# The factor lies within ``exp(-amplitude)`` and ``exp(amplitude)``, which stay far from underflow and overflow.
_HIGHEST_AMPLITUDE = 600.0


class LogPeriodicSwings(Formula):
    """`LogPeriodicSwings` is ``g*exp(amplitude*cos(beta*ln(abs(g))))`` with ``g = x - c``, on ``[-1, 1]``.

    The factor swings between ``exp(amplitude)`` and ``exp(-amplitude)``, once each time the distance to the root
    shrinks by the factor ``exp(2*pi/beta)``. The function is self-similar about its root: with ``r`` that factor,
    ``f(g/r) = f(g)/r``, so zooming in by ``r`` shows the same curve.

    The root is neither flat nor steep: at every scale, stretches where f falls far faster than a line alternate with
    stretches where it rises while x approaches the root.

    The cosine is at its top at ``abs(g) = 1``, so at ``c = 0`` the factor changes slowest at both bounds. That leaves
    ``c`` the widest range over which f keeps its sign and most of its size at the bounds.

    `LogPeriodicOscillation` is log-periodic too, but its cosine multiplies the line itself, so it changes sign at
    every half swing. Here the cosine stands in the exponent, so f changes sign only at the root.

    ``c`` shifts x, so the root lies at ``x = c``.
    """

    number = (3, 3, 1, 3)
    name = "Log-periodic swings"
    param_names = ("amplitude", "beta")

    @staticmethod
    def parametrized_fun(x: float, c: float, amplitude: float, beta: float) -> float:
        """Evaluate the line times its log-periodic factor, and 0 at the root, where the logarithm is undefined."""
        g = x - c
        if g == 0.0:
            return 0.0
        else:
            return g * math.exp(amplitude * math.cos(beta * math.log(abs(g))))

    def interval_bounds(self, amplitude: float, beta: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 that sweeps both parameters widely, and 1 at large amplitudes.

        - The second recipe holds the hardest test problems, because a larger amplitude makes f harder.
        - ``beta`` starts at 1, because below it the solvers' tolerance leaves room for less than about 4 swings, and f
          looks like a flat root.
        """
        beta_axis = ParamAxis("beta", 0.0, 2.0, 0.1, ParamNotation.POW10)
        return (
            ParamSubsetGrid(
                axes=(ParamAxis("amplitude", 0.0, 2.4, 0.1, ParamNotation.POW10), beta_axis),
                n_tuples=120,
                summary=(
                    r"Small to large swings, slow to fast: $\param{amplitude}$ from 1 to $10^{2.4}$, and "
                    r"$\param{beta}$ from 1 to $10^2$."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("amplitude", 1.4, 2.4, 0.05, ParamNotation.POW10), beta_axis),
                n_tuples=100,
                summary=(
                    r"Large swings, slow to fast: $\param{amplitude}$ from $10^{1.4}$ to $10^{2.4}$, and "
                    r"$\param{beta}$ from 1 to $10^2$."
                ),
            ),
        )

    def is_param_tuple_valid(self, amplitude: float, beta: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return 0.0 < amplitude <= _HIGHEST_AMPLITUDE and beta > 0.0

    test_cases = (
        FormulaTestCase.value(params={"amplitude": 2.0, "beta": 3.0}, x=1.0, c=0.0, expected=math.exp(2.0), rtol=1e-14),
        FormulaTestCase.value(
            params={"amplitude": 2.0, "beta": 3.0}, x=-1.0, c=0.0, expected=-math.exp(2.0), rtol=1e-14
        ),
        # half a swing closer to the root, where the cosine is -1
        FormulaTestCase.value(
            params={"amplitude": 2.0, "beta": 3.0},
            x=math.exp(-math.pi / 3.0),
            c=0.0,
            expected=math.exp(-math.pi / 3.0 - 2.0),
            rtol=1e-14,
        ),
        FormulaTestCase.value(params={"amplitude": 2.0, "beta": 3.0}, x=0.5, c=0.5, expected=0.0),  # the root
        FormulaTestCase.value(
            params={"amplitude": 2.0, "beta": 3.0}, x=0.5, c=-0.5, expected=math.exp(2.0), rtol=1e-14
        ),  # c moves the root
        FormulaTestCase.invalid(params={"amplitude": 0.0, "beta": 1.0}),
        FormulaTestCase.invalid(params={"amplitude": 700.0, "beta": 1.0}),
        FormulaTestCase.invalid(params={"amplitude": 1.0, "beta": 0.0}),
        FormulaTestCase.interval_bounds(params={"amplitude": 2.0, "beta": 3.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogPeriodicSwingsPresentation(FormulaPresentation, formula=LogPeriodicSwings):
    """This class declares what a reader sees of `LogPeriodicSwings`."""

    param_presentations = (
        ParamPresentation(
            "amplitude",
            latex_symbol="A",
            meaning=r"The amplitude of the swings in $\ln(|f|)$.",
        ),
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=r"The rate of the swings in $\ln(|\x - \c|)$, whose period there is $\frac{2 \pi}{\param{beta}}$.",
        ),
    )
    definitions = ((r"\tmp{g}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } \tmp{g} = 0 \\ "
        r"\tmp{g} \exp\left(\param{amplitude} \cos(\param{beta} \ln(|\tmp{g}|))\right) & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        "A line whose size swings up and down on the way to the root, alike on both sides, and at every scale in the "
        "same way."
    )
    notes = (
        r"The function is self-similar about its root: with $\tmp{g}$ divided by $e^{2 \pi / \param{beta}}$, $f$ is "
        r"divided by the same factor, so zooming in by that factor shows the same curve.",
    )
    param_conditions = (
        r"$0 < \param{amplitude} \le 600$, so that $f$ neither underflows nor overflows",
        r"$\param{beta} > 0$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
