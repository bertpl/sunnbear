"""This module holds a formula of Borchers (2026).

The formula comes from the row with the key ``f11`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Borchers2026FunctionF11(Formula):
    """This formula comes from Borchers (2026).

    The survey writes the source's function as ``x^9 + 0.0001``; the formula's interval is ``[-1.2, 0]``.

    Printed root: `-0.3593813664`
    """

    number = (1, 3, 5, 11)
    name = "Function f11"
    stable_id = "yk71ydqi"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**9 + 0.0001

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.2, 0.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.84, c=0.0, expected=-0.2081157485309296),
        FormulaTestCase.value(params={}, x=-0.84, c=0.3, expected=-3.2518485211566346),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.2, 0.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Borchers2026FunctionF11Presentation(FormulaPresentation, formula=Borchers2026FunctionF11):
    """This class declares what a reader sees of `Borchers2026FunctionF11`."""

    param_presentations = ()
    location_in_publication = "§5.6, f11"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{9} + 0.0001"
    interval = "[-1.2, 0]"
    summary = (
        "A 9th power plus $10^{-4}$, with 1 root, and values below $10^{-4}$ in magnitude from just below that root"
        " to 0.36 above it."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
