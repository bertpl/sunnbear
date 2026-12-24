"""This module holds a formula of Cadenas (2026)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Cadenas2026Benchmark6(Formula):
    """This formula comes from Cadenas (2026).

    The source's function is ``x^3 - 5*x + 1``; the formula's interval is ``[1, 2.8]``.
    """

    number = (1, 3, 7, 6)
    name = "Benchmark 6"
    stable_id = "kf7kz0y4"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**3 - 5 * x + 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 2.8)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.54, c=0.0, expected=-3.047736),
        FormulaTestCase.value(params={}, x=1.54, c=0.25, expected=-3.303311),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 2.8)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Cadenas2026Benchmark6Presentation(FormulaPresentation, formula=Cadenas2026Benchmark6):
    """This class declares what a reader sees of `Cadenas2026Benchmark6`."""

    param_presentations = ()
    location_in_publication = "table1.py, benchmark 6"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{3} - 5 \tmp{u} + 1"
    interval = "[1, 2.8]"
    summary = (
        "A cubic with a local minimum at a distance of 0.29 from the lower bound, and the largest of its 3 roots "
        "between that minimum and the upper bound."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
