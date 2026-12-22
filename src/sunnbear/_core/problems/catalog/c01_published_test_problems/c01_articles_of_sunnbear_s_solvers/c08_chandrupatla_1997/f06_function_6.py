"""This module holds a formula of Chandrupatla (1997).

The formula comes from the row with the key ``6`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Chandrupatla1997Function6(Formula):
    """This formula comes from Chandrupatla (1997).

    The survey writes the source's function as ``x^19``; the formula's intervals are `[-1, 4]`; `[-2, 5]`; `[-1, 10]`;
    `[-5, 50]`; `[-10, 100]`.

    Printed zero: `x = 0`.
    """

    number = (1, 1, 8, 6)
    name = "Function 6"
    stable_id = "b8yedaob"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return x**19

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=(
                    (-1.0, 4.0, 10.0),
                    (-2.0, 5.0, 10.0),
                    (-1.0, 10.0, 10.0),
                    (-5.0, 50.0, 100.0),
                    (-10.0, 100.0, 100.0),
                ),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"a": -1.0, "b": 4.0, "c_scale": 10.0}, x=0.5, c=0.0, expected=1.9073486328125e-06
        ),
        FormulaTestCase.value(
            params={"a": -1.0, "b": 4.0, "c_scale": 10.0}, x=0.5, c=0.125, expected=-0.004228282585245324
        ),
        FormulaTestCase.value(params={"a": -2.0, "b": 5.0, "c_scale": 10.0}, x=2.9, c=0.0, expected=610326124.6589988),
        FormulaTestCase.value(params={"a": -1.0, "b": 10.0, "c_scale": 10.0}, x=2.3, c=0.0, expected=7461547.09275906),
        FormulaTestCase.value(
            params={"a": -5.0, "b": 50.0, "c_scale": 100.0}, x=11.5, c=0.0, expected=1.4231771646040098e20
        ),
        FormulaTestCase.value(
            params={"a": -10.0, "b": 100.0, "c_scale": 100.0}, x=23.0, c=0.0, expected=7.461547092759071e25
        ),
        FormulaTestCase.interval_bounds(params={"a": -1.0, "b": 4.0, "c_scale": 10.0}, expected=(-1.0, 4.0)),
        FormulaTestCase.interval_bounds(params={"a": -2.0, "b": 5.0, "c_scale": 10.0}, expected=(-2.0, 5.0)),
        FormulaTestCase.interval_bounds(params={"a": -1.0, "b": 10.0, "c_scale": 10.0}, expected=(-1.0, 10.0)),
        FormulaTestCase.interval_bounds(params={"a": -5.0, "b": 50.0, "c_scale": 100.0}, expected=(-5.0, 50.0)),
        FormulaTestCase.interval_bounds(params={"a": -10.0, "b": 100.0, "c_scale": 100.0}, expected=(-10.0, 100.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Chandrupatla1997Function6Presentation(FormulaPresentation, formula=Chandrupatla1997Function6):
    """This class declares what a reader sees of `Chandrupatla1997Function6`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Table 1, function 6"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\tmp{u}^{19}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A 19th power, flat at its root of multiplicity 19 and below $10^{-4}$ in magnitude within 0.6 of that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
