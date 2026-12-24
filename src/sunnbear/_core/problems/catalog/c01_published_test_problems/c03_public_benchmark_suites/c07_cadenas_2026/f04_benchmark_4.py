"""This module holds a formula of Cadenas (2026)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Cadenas2026Benchmark4(Formula):
    """This formula comes from Cadenas (2026).

    The source's function is ``1/(x - 3.5) + 2``; the formula's interval is ``[2.9, 3.1]``.
    """

    number = (1, 3, 7, 4)
    name = "Benchmark 4"
    stable_id = "wjr7pf2p"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 0.1 * c
        return 1 / (x - 3.5) + 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (2.9, 3.1)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=2.96, c=0.0, expected=0.14814814814814814),
        FormulaTestCase.value(params={}, x=2.96, c=0.5, expected=0.3050847457627119),
        FormulaTestCase.interval_bounds(params={}, expected=(2.9, 3.1)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Cadenas2026Benchmark4Presentation(FormulaPresentation, formula=Cadenas2026Benchmark4):
    """This class declares what a reader sees of `Cadenas2026Benchmark4`."""

    param_presentations = ()
    location_in_publication = "table1.py, benchmark 4"
    definitions = ((r"\tmp{u}", r"\x - 0.1 \c"),)
    expression = r"\frac{1}{\tmp{u} - 3.5} + 2"
    interval = "[2.9, 3.1]"
    summary = "A hyperbola with 1 simple root, decreasing on the interval, with its pole 0.4 above the upper bound."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=0.1)
