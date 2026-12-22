"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f84`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class GanchovskiEtAl2026FunctionF84(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``(x - 1)*(x - 2)*(x - 3)*(x - 4)*(x - 5) - 0.05``; the formula's
    interval is ``[0.5, 5.5]``.
    """

    number = (1, 1, 13, 22)
    name = "Function f84"
    stable_id = "kyswggt0"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return (x - 1) * (x - 2) * (x - 3) * (x - 4) * (x - 5) - 0.05

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.5, 5.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=2.0, c=0.0, expected=-0.05),
        FormulaTestCase.value(params={}, x=2.0, c=0.125, expected=-9.7619140625),
        FormulaTestCase.interval_bounds(params={}, expected=(0.5, 5.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF84Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF84):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF84`."""

    param_presentations = ()
    location_in_publication = "Table 2, f84"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = (
        r"\left(\tmp{u} - 1\right) \left(\tmp{u} - 2\right) \left(\tmp{u} - 3\right) \left(\tmp{u} -"
        r" 4\right) \left(\tmp{u} - 5\right) - 0.05"
    )
    interval = "[0.5, 5.5]"
    summary = (
        r"A quintic with 5 simple roots, each within 0.013 of an integer plus $10 \c$, and much flatter between "
        r"its roots than outside them."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
