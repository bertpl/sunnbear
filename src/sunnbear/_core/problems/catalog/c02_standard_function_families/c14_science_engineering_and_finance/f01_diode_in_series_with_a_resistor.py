"""This formula is the circuit equation of a diode in series with a resistor, ``exp(s*(x - c)) - 1 + (x - c) - d``."""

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


class DiodeInSeriesWithAResistorParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `DiodeInSeriesWithAResistor`."""

    S_IS_POSITIVE = r"$\param{s} > 0$"
    D_IS_NOT_0 = r"$\param{d} \ne 0$"


class DiodeInSeriesWithAResistor(Formula):
    """`DiodeInSeriesWithAResistor` is ``exp(s*u) - 1 + u - d`` with ``u = x - c``, for ``x`` between 0 and ``d``.

    A voltage supply drives a current through a diode and a resistor in series. ``x`` is the voltage over the diode,
    and ``exp(s*x) - 1`` is the voltage over the resistor, caused by the current that Shockley's diode equation gives.
    The 2 voltages add up to the supply voltage ``d``.

    Every voltage is divided by the resistance times the diode's saturation current.

    The function always increases, and its root lies between 0 and ``d``, so these are the bounds of the interval.

    - ``s`` is the steepness of the exponential, above 0.
    - ``d`` is the supply voltage: positive where it drives the diode in its forward direction, negative in the reverse
      direction.

    ``c`` shifts x.

    The root has no expression in elementary functions, so the formula cannot avoid cancellation next to the
    root by computing with the distance between ``x`` and the root. It computes ``exp(s*u) - 1`` with ``expm1``.
    Rounding makes the formula exactly 0 on a band around the root, which is far narrower than the accuracy to which a
    solver finds the root.

    References:
        - Shockley, W. (1949). The Theory of p-n Junctions in Semiconductors and p-n Junction Transistors. Bell System
          Technical Journal, 28(3), 435-489. https://doi.org/10.1002/j.1538-7305.1949.tb03645.x
    """

    number = (2, 14, 1)
    name = "Diode in series with a resistor"
    stable_id = "xavrdmno"
    param_names = ("s", "d")
    param_conditions = (DiodeInSeriesWithAResistorParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, s: float, d: float) -> float:
        """Evaluate ``exp(s*u) - 1 + u - d`` at ``u = x - c``."""
        u = x - c
        return math.expm1(s * u) + u - d

    def interval_bounds(self, s: float, d: float) -> tuple[float, float]:
        """Return the interval between 0 and ``d``."""
        return (min(0.0, d), max(0.0, d))

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: a supply that drives the diode in its forward direction, and one in its reverse direction.

        - Forward: ``s`` from 1 to 4096 and ``d`` from 1/64 to 1024. Candidate validation rejects the tuples
          in which ``abs(f)`` exceeds `HIGHEST_ABS_FUNCTION_VALUE` at the upper bound.
        - Reverse: ``s`` from 4 to 4096 and ``d`` from -2 to -1/32.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("s", 0.0, 12.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -6.0, 10.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=300,
                summary=(
                    "The supply drives the diode in its forward direction: the root lies on the rise of an exponential "
                    "or to the left of it. The rise can be extremely steep."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("s", 2.0, 12.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", -5.0, 1.0, 0.25, ParamNotation.NEG_POW2),
                ),
                n_tuples=100,
                summary=(
                    "The supply drives the diode in its reverse direction: the function is nearly a line, with a bend "
                    "next to the upper bound."
                ),
            ),
        )

    def check_param_tuple_validity(self, s: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DiodeInSeriesWithAResistorParamConditions
        if not s > 0.0:
            return ParamTupleValidity.new_invalid(conditions.S_IS_POSITIVE)
        elif d == 0.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_NOT_0)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"s": 2.0, "d": 1.0}, x=0.0, c=0.0, expected=-1.0),  # at the lower bound, -d
        FormulaTestCase.value(params={"s": 2.0, "d": 1.0}, x=1.0, c=0.0, expected=math.exp(2.0) - 1.0),
        FormulaTestCase.value(params={"s": 2.0, "d": 1.0}, x=0.75, c=0.25, expected=math.e - 1.5),  # c moves the curve
        # the root, at log(2) for s = 1 and d = 1 + log(2)
        FormulaTestCase.value(params={"s": 1.0, "d": 1.0 + math.log(2.0)}, x=math.log(2.0), c=0.0, expected=0.0),
        FormulaTestCase.value(params={"s": 4.0, "d": -2.0}, x=-1.0, c=0.0, expected=math.exp(-4.0)),  # reverse
        FormulaTestCase.invalid(params={"s": 0.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"s": 2.0, "d": 0.0}),  # no interval
        FormulaTestCase.interval_bounds(params={"s": 2.0, "d": 1.0}, expected=(0.0, 1.0)),
        FormulaTestCase.interval_bounds(params={"s": 4.0, "d": -2.0}, expected=(-2.0, 0.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DiodeInSeriesWithAResistorPresentation(FormulaPresentation, formula=DiodeInSeriesWithAResistor):
    """This class declares what a reader sees of `DiodeInSeriesWithAResistor`."""

    param_presentations = (
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=(
                "The steepness of the diode's exponential: the resistance times the saturation current, divided "
                "by the thermal voltage."
            ),
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                "The supply voltage, divided by the resistance times the saturation current. It is also a bound of "
                "the interval."
            ),
        ),
    )
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{\param{s} \tmp{u}} - 1 + \tmp{u} - \param{d}"
    interval = r"[\min(0, \param{d}), \max(0, \param{d})]"
    summary = (
        "The equation for the voltage over a diode in series with a resistor and a voltage supply: an exponential plus "
        "a line, with 1 root. For a positive supply voltage, the exponential can be extremely steep."
    )
    notes = (
        r"Shockley's equation gives the current through a diode at the voltage $V$ as $I_0 (e^{V / V_T} - 1)$, with "
        r"$I_0$ the saturation current and $V_T$ the thermal voltage. With a resistor $R$ and a supply voltage $V_S$, "
        r"the voltages in the circuit add up to $$V + R I_0 (e^{V / V_T} - 1) = V_S.$$",
        r"Every voltage is divided by $R I_0$, which gives $\tmp{u} = \frac{V}{R I_0}$, "
        r"$\param{s} = \frac{R I_0}{V_T}$ and $\param{d} = \frac{V_S}{R I_0}$.",
        "The voltage over the diode lies between 0 and the supply voltage, so these are the bounds of the interval.",
        r"$e^{\param{s} \tmp{u}} - 1$ is computed without cancellation next to $\tmp{u} = 0$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
