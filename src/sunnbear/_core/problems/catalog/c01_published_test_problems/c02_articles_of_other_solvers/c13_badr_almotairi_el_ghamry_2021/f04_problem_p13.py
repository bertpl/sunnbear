"""This module holds a formula of Badr, Almotairi, El Ghamry (2021).

The formula comes from the row with the key ``P13`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class BadrAlmotairiElGhamry2021ProblemP13(Formula):
    """This formula comes from Badr, Almotairi, El Ghamry (2021).

    The survey writes the source's function as ``sin(x)*sinh(x) + 1``; the formula's interval is ``[3, 4]``.
    """

    number = (1, 2, 13, 4)
    name = "Problem P13"
    stable_id = "jb38iz7z"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.sin(x) * math.sinh(x) + 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (3.0, 4.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=3.3, c=0.0, expected=-1.1355419428752576),
        FormulaTestCase.value(params={}, x=3.3, c=0.25, expected=1.9634878780732081),
        FormulaTestCase.interval_bounds(params={}, expected=(3.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BadrAlmotairiElGhamry2021ProblemP13Presentation(FormulaPresentation, formula=BadrAlmotairiElGhamry2021ProblemP13):
    """This class declares what a reader sees of `BadrAlmotairiElGhamry2021ProblemP13`."""

    param_presentations = ()
    location_in_publication = "Table 1, P13"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\sin{\left(\tmp{u} \right)} \sinh{\left(\tmp{u} \right)} + 1"
    interval = "[3, 4]"
    summary = (
        "A function concave on the interval and steepest at the upper bound, with 1 simple root 0.86 above a maximum."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
