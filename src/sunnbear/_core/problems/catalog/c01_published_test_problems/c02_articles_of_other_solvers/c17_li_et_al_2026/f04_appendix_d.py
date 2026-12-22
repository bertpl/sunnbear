"""This module holds a formula of Li et al. (2026).

The formula comes from the row with the key ``App. D`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class LiEtAl2026AppendixD(Formula):
    """This formula comes from Li et al. (2026).

    The survey writes the source's function as ``x^3 - 3*x^2 + x + 1``; the formula's interval is `(0, 2)`; starting
    value `x0 = 0`.

    Example of the R code for eq. (7.1) (`a3 = 1`, `a2 = -3`, `a1 = 1`, `a0 = 1`, `m = 3`); output root `1`. Appendix E
    solves the same cubic in closed form: roots `2.4142136`, `-0.4142136`, `1`.
    """

    number = (1, 2, 17, 4)
    name = "Appendix D"
    stable_id = "jk652q5l"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**3 - 3 * x**2 + x + 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.6, c=0.0, expected=0.736),
        FormulaTestCase.value(params={}, x=0.6, c=0.5, expected=1.071),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LiEtAl2026AppendixDPresentation(FormulaPresentation, formula=LiEtAl2026AppendixD):
    """This class declares what a reader sees of `LiEtAl2026AppendixD`."""

    param_presentations = ()
    location_in_publication = "Appendix D"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{3} - 3 \tmp{u}^{2} + \tmp{u} + 1"
    interval = "[0, 2]"
    summary = (
        "A cubic, point-symmetric about its root on the interval, with a local extremum 0.82 to either side of that"
        " root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
