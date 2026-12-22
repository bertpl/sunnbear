"""This module holds a formula of Oliveira, Takahashi (2021).

The formula comes from the row with the key ``1.4`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class OliveiraTakahashi2021WellBehavedFunction4(Formula):
    """This formula comes from Oliveira, Takahashi (2021).

    The survey writes the source's function as ``4*x^5 + x^2 + 1``; the formula's interval is ``[-1, 1]``.
    """

    number = (1, 1, 11, 3)
    name = "Well-behaved function 4"
    stable_id = "bpasbwj6"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 4 * x**5 + x**2 + 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=1.11904),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=-0.5519600000000002),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class OliveiraTakahashi2021WellBehavedFunction4Presentation(
    FormulaPresentation, formula=OliveiraTakahashi2021WellBehavedFunction4
):
    """This class declares what a reader sees of `OliveiraTakahashi2021WellBehavedFunction4`."""

    param_presentations = ()
    location_in_publication = "Table 1, well-behaved function 4"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"4 \tmp{u}^{5} + \tmp{u}^{2} + 1"
    interval = "[-1, 1]"
    summary = (
        "A quintic, nearly flat between a local maximum and a local minimum above 0, with 1 simple root 0.38 below "
        "that maximum."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
