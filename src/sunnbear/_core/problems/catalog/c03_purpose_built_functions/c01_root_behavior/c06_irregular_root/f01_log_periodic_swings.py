"""This formula is the line ``u = x - c`` times a factor that swings up and down periodically in ``ln(abs(u))``."""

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
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE


class LogPeriodicSwingsParamConditions(ParamConditionsEnum):
    """`LogPeriodicSwingsParamConditions` holds the conditions on the parameters of `LogPeriodicSwings`."""

    LOG_AMPLITUDE_IS_POSITIVE = r"$\param{log_amplitude} > 0$"
    FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"$|f| \le 2 e^{\param{log_amplitude}} \le 10^{150}$, so that $f$ stays far from overflow for every $\c$ of "
        "the benchmark"
    )
    BETA_IS_POSITIVE = r"$\param{beta} > 0$"


class LogPeriodicSwings(Formula):
    """`LogPeriodicSwings` is ``u*exp(log_amplitude*cos(beta*ln(abs(u))))`` with ``u = x - c``, on ``[-1, 1]``.

    The factor swings between ``exp(log_amplitude)`` and ``exp(-log_amplitude)``, once each time the distance to the
    root shrinks by the factor ``exp(2*pi/beta)``. The function is self-similar about its root: ``f(u/r) = f(u)/r`` for
    ``r = exp(2*pi/beta)``, so zooming in by ``r`` shows the same curve.

    The root is neither flat nor steep: as x approaches the root, ``abs(f)`` alternates at every scale between falling
    faster than a line and falling more slowly, or even rising if ``log_amplitude*beta > 1``.

    The cosine is at its maximum at ``abs(u) = 1``, so at ``c = 0`` the factor changes slowest at both bounds. The
    benchmark samples ``c`` only from a range in which f keeps a minimum share of its magnitude at both bounds, so a
    slow change there makes that range wide.

    `LogPeriodicOscillation` is log-periodic too, but its cosine multiplies the line itself, so that formula changes
    sign at every half swing. Here the cosine stands in the exponent, so f changes sign only at the root.

    ``c`` shifts x, so the root lies at ``x = c``.
    """

    number = (3, 1, 6, 1)
    name = "Log-periodic swings"
    stable_id = "d2wmw1e7"
    param_names = ("log_amplitude", "beta")
    param_conditions = (LogPeriodicSwingsParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, log_amplitude: float, beta: float) -> float:
        """Evaluate the line times its log-periodic factor, and 0 at the root, where the logarithm is undefined."""
        u = x - c
        if u == 0.0:
            return 0.0
        else:
            return u * math.exp(log_amplitude * math.cos(beta * math.log(abs(u))))

    def interval_bounds(self, log_amplitude: float, beta: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 that sweeps both parameters widely, and 1 at a large `log_amplitude`.

        - The recipe at a large `log_amplitude` adds more of the hardest test problems: a larger `log_amplitude` makes f
          harder, until the difficulty levels off.
        - ``beta`` starts at 1, because below 1, the factor makes fewer than about 4 swings from a bound to the point
          near the root where the solvers stop, so f resembles a function with a flat root.
        """
        beta_axis = ParamAxis("beta", 0.0, 2.0, 0.1, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(ParamAxis("log_amplitude", 0.0, 2.5, 0.1, ParamNotation.POW10), beta_axis),
                n_tuples=120,
                summary=(
                    "Moderate to extremely large swings. Larger swings are harder, until the difficulty levels off."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("log_amplitude", 1.4, 2.5, 0.05, ParamNotation.POW10), beta_axis),
                n_tuples=100,
                summary=(
                    "Extremely large swings, over many orders of magnitude, which add more of the hardest test "
                    "problems of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, log_amplitude: float, beta: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogPeriodicSwingsParamConditions
        if not log_amplitude > 0.0:
            return ParamTupleValidity.new_invalid(conditions.LOG_AMPLITUDE_IS_POSITIVE)
        elif not beta > 0.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_POSITIVE)

        # For a ``c`` other than 0, ``abs(f)`` can be largest inside the interval, where the search for the c-range does
        # not check it. The exponent is capped so that the power does not overflow; at the cap, the power already
        # exceeds the limit.
        if not 2.0 * math.exp(min(log_amplitude, 700.0)) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"log_amplitude": 2.0, "beta": 3.0}, x=1.0, c=0.0, expected=math.exp(2.0), rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"log_amplitude": 2.0, "beta": 3.0}, x=-1.0, c=0.0, expected=-math.exp(2.0), rtol=1e-14
        ),
        # Here x lies half a swing closer to the root, where the cosine is -1.
        FormulaTestCase.value(
            params={"log_amplitude": 2.0, "beta": 3.0},
            x=math.exp(-math.pi / 3.0),
            c=0.0,
            expected=math.exp(-math.pi / 3.0 - 2.0),
            rtol=1e-14,
        ),
        FormulaTestCase.value(params={"log_amplitude": 2.0, "beta": 3.0}, x=0.5, c=0.5, expected=0.0),  # x is the root
        FormulaTestCase.value(
            params={"log_amplitude": 2.0, "beta": 3.0}, x=0.5, c=-0.5, expected=math.exp(2.0), rtol=1e-14
        ),  # c moves the root
        FormulaTestCase.invalid(params={"log_amplitude": 0.0, "beta": 1.0}),
        FormulaTestCase.invalid(params={"log_amplitude": 400.0, "beta": 1.0}),
        FormulaTestCase.invalid(params={"log_amplitude": 1.0, "beta": 0.0}),
        FormulaTestCase.interval_bounds(params={"log_amplitude": 2.0, "beta": 3.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogPeriodicSwingsPresentation(FormulaPresentation, formula=LogPeriodicSwings):
    """This class declares what a reader sees of `LogPeriodicSwings`."""

    param_presentations = (
        ParamPresentation(
            "log_amplitude",
            latex_symbol="A",
            meaning=r"The amplitude of the swings in $\ln(|f|)$.",
        ),
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=r"The rate of the swings: their period in $\ln(|\x - \c|)$ is $\frac{2 \pi}{\param{beta}}$.",
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } \tmp{u} = 0 \\ "
        r"\tmp{u} \exp\left(\param{log_amplitude} \cos(\param{beta} \ln(|\tmp{u}|))\right) & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        "A line times a factor that swings up and down as x approaches the root, in the same way on both sides of "
        "the root and at every scale."
    )
    notes = (
        r"The function is self-similar about its root: dividing $\tmp{u}$ by $e^{2 \pi / \param{beta}}$ divides $f$ by "
        r"the same factor, so zooming in by that factor shows the same curve.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
