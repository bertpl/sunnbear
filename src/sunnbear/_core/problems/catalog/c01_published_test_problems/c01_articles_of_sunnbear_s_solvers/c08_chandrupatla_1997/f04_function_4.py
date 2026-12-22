"""This module holds a formula of Chandrupatla (1997).

The formula comes from the row with the key ``4`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Chandrupatla1997Function4(Formula):
    """This formula comes from Chandrupatla (1997).

    The survey writes the source's function as ``6*(x - 2)^5``; the formula's intervals are `[0, 5]`; `[-10, 10]`;
    `[-1E4, 1E4]`; `[-1E6, 1E6]`; `[-1E10, 1E10]`.

    Printed zero: `x = 2`.
    """

    number = (1, 1, 8, 4)
    name = "Function 4"
    stable_id = "rj0gbj1i"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return 6 * (x - 2) ** 5

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=(
                    (0.0, 5.0, 10.0),
                    (-10.0, 10.0, 10.0),
                    (-10000.0, 10000.0, 10000.0),
                    (-1000000.0, 1000000.0, 1000000.0),
                    (-10000000000.0, 10000000000.0, 10000000000.0),
                ),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=-0.1875),
        FormulaTestCase.value(params={"a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.125, expected=-98.478515625),
        FormulaTestCase.value(params={"a": -10.0, "b": 10.0, "c_scale": 10.0}, x=-4.0, c=0.0, expected=-46656.0),
        FormulaTestCase.value(
            params={"a": -10000.0, "b": 10000.0, "c_scale": 10000.0}, x=-4000.0, c=0.0, expected=-6.15937536768192e18
        ),
        FormulaTestCase.value(
            params={"a": -1000000.0, "b": 1000000.0, "c_scale": 1000000.0},
            x=-400000.0,
            c=0.0,
            expected=-6.144153601536008e28,
        ),
        FormulaTestCase.value(
            params={"a": -10000000000.0, "b": 10000000000.0, "c_scale": 10000000000.0},
            x=-4000000000.0,
            c=0.0,
            expected=-6.14400001536e48,
        ),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 5.0, "c_scale": 10.0}, expected=(0.0, 5.0)),
        FormulaTestCase.interval_bounds(params={"a": -10.0, "b": 10.0, "c_scale": 10.0}, expected=(-10.0, 10.0)),
        FormulaTestCase.interval_bounds(
            params={"a": -10000.0, "b": 10000.0, "c_scale": 10000.0}, expected=(-10000.0, 10000.0)
        ),
        FormulaTestCase.interval_bounds(
            params={"a": -1000000.0, "b": 1000000.0, "c_scale": 1000000.0}, expected=(-1000000.0, 1000000.0)
        ),
        FormulaTestCase.interval_bounds(
            params={"a": -10000000000.0, "b": 10000000000.0, "c_scale": 10000000000.0},
            expected=(-10000000000.0, 10000000000.0),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Chandrupatla1997Function4Presentation(FormulaPresentation, formula=Chandrupatla1997Function4):
    """This class declares what a reader sees of `Chandrupatla1997Function4`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Table 1, function 4"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"6 \left(\tmp{u} - 2\right)^{5}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"A 5th power with a root of multiplicity 5, reaching at least $6 \cdot 10^{50}$ in magnitude on the widest"
        r" interval."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
