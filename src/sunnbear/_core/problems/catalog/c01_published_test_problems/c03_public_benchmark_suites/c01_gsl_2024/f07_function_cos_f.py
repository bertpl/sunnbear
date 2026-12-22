"""This module holds a formula of GSL (2024).

The formula comes from the row with the key ``cos_f`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Gsl2024FunctionCosF(Formula):
    """This formula comes from GSL (2024).

    The survey writes the source's function as ``cos(x)``; the formula's intervals are ``[0, 3], [-3, 0]``.

    Starting points 0.6, -2.5; derivative given
    """

    number = (1, 3, 1, 7)
    name = "Function cos_f"
    stable_id = "cojviem5"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return math.cos(x)

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((0.0, 3.0, 1.0), (-3.0, 0.0, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0, "b": 3.0, "c_scale": 1.0}, x=0.9, c=0.0, expected=0.6216099682706644),
        FormulaTestCase.value(params={"a": 0.0, "b": 3.0, "c_scale": 1.0}, x=0.9, c=0.75, expected=0.9887710779360422),
        FormulaTestCase.value(
            params={"a": -3.0, "b": 0.0, "c_scale": 1.0}, x=-2.1, c=0.0, expected=-0.5048461045998576
        ),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 3.0, "c_scale": 1.0}, expected=(0.0, 3.0)),
        FormulaTestCase.interval_bounds(params={"a": -3.0, "b": 0.0, "c_scale": 1.0}, expected=(-3.0, 0.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Gsl2024FunctionCosFPresentation(FormulaPresentation, formula=Gsl2024FunctionCosF):
    """This class declares what a reader sees of `Gsl2024FunctionCosF`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "test_funcs.c, cos_f"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\cos{\left(\tmp{u} \right)}"
    interval = r"[\param{a}, \param{b}]"
    summary = "The cosine on 2 intervals that mirror each other, each with 1 root, at which the cosine is steepest."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
