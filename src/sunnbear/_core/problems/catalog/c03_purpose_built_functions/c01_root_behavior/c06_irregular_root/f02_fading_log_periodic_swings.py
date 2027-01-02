"""This formula is the line ``u = x - c`` times a positive factor whose log-periodic swings fade away from the root."""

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


class FadingLogPeriodicSwingsParamConditions(ParamConditionsEnum):
    """`FadingLogPeriodicSwingsParamConditions` holds the conditions on the parameters of `FadingLogPeriodicSwings`."""

    LOG_AMPLITUDE_IS_POSITIVE = r"$\param{log_amplitude} > 0$"
    FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"$|f| \le 2 e^{\param{log_amplitude}} \le 10^{150}$, so that $f$ stays far from overflow for every $\c$ of "
        "the benchmark"
    )
    BETA_IS_POSITIVE = r"$\param{beta} > 0$"
    D_IS_IN_RANGE = r"$0 < \param{d} \le 1$, the distance from the root to both bounds at $\c = 0$"


class FadingLogPeriodicSwings(Formula):
    """`FadingLogPeriodicSwings` is ``u*exp(A*cos(beta*ln(abs(u)))/(1 + (u/d)^2))`` with ``u = x - c``, on ``[-1, 1]``.

    ``A`` stands for the parameter ``log_amplitude``. The formula is `LogPeriodicSwings` with swings that fade away from
    the root:

    - much closer to the root than ``d``, the 2 formulas are nearly the same: the factor swings between ``exp(A)`` and
      ``exp(-A)``, once each time the distance to the root shrinks by the factor ``exp(2*pi/beta)``;
    - at the distance ``d``, the amplitude of the swings in ``ln(abs(f))`` has halved;
    - much farther from the root, the factor is nearly 1, so f is nearly the line ``u``.

    The factor is always positive, so f changes sign only at its root.

    ``c`` shifts x, so the root lies at ``x = c``.
    """

    number = (3, 1, 6, 2)
    name = "Fading log-periodic swings"
    stable_id = "ihkjgf4u"
    param_names = ("log_amplitude", "beta", "d")
    param_conditions = (FadingLogPeriodicSwingsParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, log_amplitude: float, beta: float, d: float) -> float:
        """Evaluate the line times its swinging factor, and 0 at the root, where the logarithm is undefined."""
        u = x - c
        if u == 0.0:
            return 0.0
        else:
            return u * math.exp(log_amplitude * math.cos(beta * math.log(abs(u))) / (1.0 + (u / d) * (u / d)))

    def interval_bounds(self, log_amplitude: float, beta: float, d: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes, by the size of the swings: weak, moderate, extremely large, and hardly any.

        - The 3 recipes with clear swings keep ``d`` small, and smaller for larger swings, so that f is nearly a line
          outside a narrow zone around the root. Large swings over the whole interval are what `LogPeriodicSwings`
          covers.
        - ``d`` is not much smaller than 2^-15 in the recipe of moderate swings, because candidate validation then
          rejects most test problems as linear.
        - The recipe with hardly any swings adds the easiest test problems. It starts at a ``log_amplitude`` of 10^-8,
          where the difficulty has levelled off, and takes a large ``d``, because f would otherwise be too close to a
          line.
        """
        beta_axis = ParamAxis("beta", 0.0, 2.0, 0.1, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("log_amplitude", -2.0, 0.0, 0.1, ParamNotation.POW10),
                    beta_axis,
                    ParamAxis("d", -10.0, -5.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=70,
                summary="Weak swings close to the root, starting from nearly a straight line.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("log_amplitude", 0.0, 1.0, 0.05, ParamNotation.POW10),
                    beta_axis,
                    ParamAxis("d", -15.0, -5.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "Moderate swings, which stay close to the root, so that the rest of the function is nearly a line. "
                    "Larger swings are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("log_amplitude", 1.0, 2.5, 0.05, ParamNotation.POW10),
                    beta_axis,
                    ParamAxis("d", -20.0, -10.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "Extremely large swings, over many orders of magnitude, in a zone so narrow that most of the "
                    "function is nearly a line."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("log_amplitude", -8.0, -2.0, 0.25, ParamNotation.POW10),
                    beta_axis,
                    ParamAxis("d", -5.0, 0.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=30,
                summary=(
                    "Swings so weak that the function is almost a straight line, which gives the easiest test problems "
                    "of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, log_amplitude: float, beta: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = FadingLogPeriodicSwingsParamConditions
        if not log_amplitude > 0.0:
            return ParamTupleValidity.new_invalid(conditions.LOG_AMPLITUDE_IS_POSITIVE)
        elif not beta > 0.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_POSITIVE)
        elif not 0.0 < d <= 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)

        # ``abs(f)`` can be largest inside the interval, where the search for the c-range does not check it. The
        # exponent is capped so that the power does not overflow; at the cap, the power already exceeds the limit.
        if not 2.0 * math.exp(min(log_amplitude, 700.0)) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at abs(u) = 1, the cosine is 1, and at d = 1 the amplitude has halved there
        FormulaTestCase.value(
            params={"log_amplitude": 2.0, "beta": 3.0, "d": 1.0}, x=1.0, c=0.0, expected=math.exp(1.0), rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"log_amplitude": 2.0, "beta": 3.0, "d": 1.0}, x=-1.0, c=0.0, expected=-math.exp(1.0), rtol=1e-14
        ),
        # half a swing closer to the root, here at abs(u) = 1/2, the cosine is -1
        FormulaTestCase.value(
            params={"log_amplitude": 2.0, "beta": math.pi / math.log(2.0), "d": 1.0},
            x=0.5,
            c=0.0,
            expected=0.5 * math.exp(-1.6),
            rtol=1e-14,
        ),
        FormulaTestCase.value(  # c moves the root
            params={"log_amplitude": 2.0, "beta": 3.0, "d": 1.0}, x=0.5, c=-0.5, expected=math.exp(1.0), rtol=1e-14
        ),
        FormulaTestCase.value(params={"log_amplitude": 2.0, "beta": 3.0, "d": 1.0}, x=0.5, c=0.5, expected=0.0),
        FormulaTestCase.invalid(params={"log_amplitude": 0.0, "beta": 1.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"log_amplitude": 400.0, "beta": 1.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"log_amplitude": 1.0, "beta": 0.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"log_amplitude": 1.0, "beta": 1.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"log_amplitude": 1.0, "beta": 1.0, "d": 2.0}),
        FormulaTestCase.interval_bounds(params={"log_amplitude": 2.0, "beta": 3.0, "d": 0.5}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class FadingLogPeriodicSwingsPresentation(FormulaPresentation, formula=FadingLogPeriodicSwings):
    """This class declares what a reader sees of `FadingLogPeriodicSwings`."""

    param_presentations = (
        ParamPresentation(
            "log_amplitude",
            latex_symbol="A",
            meaning=r"The amplitude of the swings in $\ln(|f|)$, close to the root.",
        ),
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=r"The rate of the swings: their period in $\ln(|\x - \c|)$ is $\frac{2 \pi}{\param{beta}}$.",
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning="The distance from the root at which the amplitude has halved. Farther out, the swings fade.",
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } \tmp{u} = 0 \\ "
        r"\tmp{u} \exp\left(\frac{\param{log_amplitude} \cos(\param{beta} \ln(|\tmp{u}|))}"
        r"{1 + \left(\frac{\tmp{u}}{\param{d}}\right)^2}\right) & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        "A line times a factor that swings up and down as x approaches the root. Close to the root, the swings are the "
        "same at every scale. Away from it, they fade, and the function becomes a line."
    )
    notes = (
        r"The factor is always positive, so $f$ changes sign only at its root $\x = \c$.",
        r'The swings are those of the formula "Log-periodic swings", which do not fade. Much closer to the root than '
        r"$\param{d}$, the 2 formulas are nearly the same.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
