"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f27`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import sign


class GanchovskiEtAl2026FunctionF27(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``(81 - p(x)*(108 - p(x)*(54 - p(x)*(12 - p(x)))))*sign(p(x) - 3)``,
    where ``p(x) = x + 1.11111``; the formula's interval is ``[1, 3]``.

    ``Test Functions.pdf`` prints ``p(x) = x + 1.11``.
    """

    number = (1, 1, 13, 4)
    name = "Function f27"
    stable_id = "meth22g1"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        p = x + 1.11111
        return (81 - p * (108 - p * (54 - p * (12 - p)))) * sign(p - 3)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.6, c=0.0, expected=-0.006965142972726102),
        FormulaTestCase.value(params={}, x=1.6, c=0.5, expected=-0.38731632624146395),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF27Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF27):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF27`."""

    param_presentations = ()
    location_in_publication = "Table 2, f27"
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{p}", r"\tmp{u} + 1.11111"),
    )
    expression = r"(81 - \tmp{p}(108 - \tmp{p}(54 - \tmp{p}(12 - \tmp{p})))) \operatorname{sgn}(\tmp{p} - 3)"
    interval = "[1, 3]"
    summary = (
        r"A 4th power in Horner form times the sign of its base, with rounding errors deciding its sign within "
        r"about $5 \cdot 10^{-4}$ of its root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
