"""This module holds a formula of Chapra, Canale (2015).

The formula comes from the row with the key ``§8.3, (8.19), (8.20), Fig. 8.4`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ChapraCanale2015Figure84(Formula):
    """This formula comes from Chapra, Canale (2015).

    The survey writes the source's function as ``exp(-R*t/(2*L))*cos(sqrt(1/(L*C) - (R/(2*L))^2)*t) - q/q0``, with the
    parameters `L = 5` H, `C = 10^-4` F, `t = 0.05` s, `q/q0 = 0.01`; the formula's interval is ``[0, 400]``.

    Unknown ``R``, the resistance (ohm) at which the capacitor's charge decays to 1% of its initial value in 0.05 s.
    Printed with the values as (8.20), ``exp(-0.005*R)*cos(sqrt(2000 - 0.01*R^2)*0.05) - 0.01``, which needs ``2000 -
    0.01*R^2 > 0``. 21 bisection iterations give ``R = 328.1515``.

    The formula's ``x`` is the source's ``R``, and the parameters' published values are constants of the function.
    """

    number = (1, 4, 8, 7)
    name = "Figure 8.4"
    stable_id = "jfi9xi0z"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1000.0 * c
        inductance, capacitance, t = 5.0, 1e-4, 0.05
        omega = math.sqrt(1.0 / (inductance * capacitance) - (x / (2.0 * inductance)) ** 2)
        return math.exp(-x * t / (2.0 * inductance)) * math.cos(omega * t) - 0.01

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 400.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=120.0, c=0.0, expected=-0.3122612452758301),
        FormulaTestCase.value(params={}, x=120.0, c=0.1, expected=-0.5669375904661977),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 400.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChapraCanale2015Figure84Presentation(FormulaPresentation, formula=ChapraCanale2015Figure84):
    """This class declares what a reader sees of `ChapraCanale2015Figure84`."""

    param_presentations = ()
    location_in_publication = "§8.3, Eqs. (8.19), (8.20), Fig. 8.4"
    definitions = (
        (r"\tmp{u}", r"\x - 1000 \c"),
        (r"\tmp{L}", "5"),
        (r"\tmp{C}", r"10^{-4}"),
        (r"\tmp{t}", "0.05"),
        (r"\tmp{\omega}", r"\sqrt{\frac{1}{\tmp{L} \tmp{C}} - \left(\frac{\tmp{u}}{2 \tmp{L}}\right)^2}"),
    )
    expression = r"e^{-\tmp{u} \tmp{t} / (2 \tmp{L})} \cos(\tmp{\omega} \tmp{t}) - 0.01"
    interval = "[0, 400]"
    summary = (
        "The relative charge left on an RLC circuit's capacitor after 0.05 s, minus a target of 1%, as an "
        "increasing function of the resistance with 1 simple root."
    )
    notes = (r"$\tmp{u}$ is the source's variable $R$, the resistance, in ohms.",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1000.0)
