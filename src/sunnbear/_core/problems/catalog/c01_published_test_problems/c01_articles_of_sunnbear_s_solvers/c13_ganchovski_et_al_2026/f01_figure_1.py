"""This module holds a formula of Ganchovski et al. (2026)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class GanchovskiEtAl2026Figure1(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The source's function is ``11*x^11 - 5``; the formula's interval is ``[0.1, 1]``.

    The right plot of Figure 1 shows how function values of similar magnitude at the 2 interval bounds speed up linear
    interpolation; the article reports no run on this function.
    """

    number = (1, 1, 13, 1)
    name = "Figure 1"
    stable_id = "a4zr653m"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 11 * x**11 - 5

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.1, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.55, c=0.0, expected=-4.984675642691792),
        FormulaTestCase.value(params={}, x=0.55, c=-0.4, expected=1.2568010150410647),
        FormulaTestCase.interval_bounds(params={}, expected=(0.1, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026Figure1Presentation(FormulaPresentation, formula=GanchovskiEtAl2026Figure1):
    """This class declares what a reader sees of `GanchovskiEtAl2026Figure1`."""

    param_presentations = ()
    location_in_publication = "Fig. 1, right plot"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"11 \tmp{u}^{11} - 5"
    interval = "[0.1, 1]"
    summary = (
        "An 11th power minus 5, with 1 root, steep toward the upper bound and within 0.05 of $-5$ on the interval "
        "more than 0.32 below that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
