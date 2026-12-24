"""This module holds a formula of Cadenas (2026)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Cadenas2026Benchmark2(Formula):
    """This formula comes from Cadenas (2026).

    The source's function is ``0.1*(x - 2)*(x - 5)*(x - 8)``; the formula's interval is ``[4, 6]``.
    """

    number = (1, 3, 7, 2)
    name = "Benchmark 2"
    stable_id = "vvnh3db3"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 0.1 * (x - 2) * (x - 5) * (x - 8)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (4.0, 6.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=4.6, c=0.0, expected=0.3536),
        FormulaTestCase.value(params={}, x=4.6, c=0.25, expected=0.5575375),
        FormulaTestCase.interval_bounds(params={}, expected=(4.0, 6.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Cadenas2026Benchmark2Presentation(FormulaPresentation, formula=Cadenas2026Benchmark2):
    """This class declares what a reader sees of `Cadenas2026Benchmark2`."""

    param_presentations = ()
    location_in_publication = "table1.py, benchmark 2"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"0.1 \left(\tmp{u} - 2\right) \left(\tmp{u} - 5\right) \left(\tmp{u} - 8\right)"
    interval = "[4, 6]"
    summary = (
        "A cubic on a short interval around the middle one of its 3 roots, where it is decreasing and nearly a "
        "straight line."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
