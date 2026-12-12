"""`compute_curve_shifts_per_unit_of_c` returns how far a test problem's curve moves per unit of c, from its formula's
declaration."""

import pytest

from sunnbear._core.function_curve import compute_curve_shifts_per_unit_of_c
from sunnbear._core.problems.core import (
    UNDECLARED_SHIFT_AMOUNT,
    CRange,
    CurveShiftsPerUnitOfC,
    Formula,
    FormulaParam,
    ParamAxis,
    ParamProductGrid,
    ParamRecipe,
    ScalesX,
    ShiftsXOrY,
)
from tests.problems.helpers.example_formulas import ExampleCubic

_C_RANGE = CRange(c_min=-0.5, c_max=0.5)


def test_the_shifts_follow_the_formula_s_declaration():
    """The shifts of an example cubic, which subtracts ``c`` from f, are 0 along x and -1 along y."""
    # --- arrange ----------------------
    problem = ExampleCubic().build_all_candidates()[0].calibrated(_C_RANGE)

    # --- act --------------------------
    shifts = compute_curve_shifts_per_unit_of_c(problem)

    # --- assert -----------------------
    assert shifts == CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.0, y_shift_per_unit_of_c=-1.0)


@pytest.mark.parametrize(
    "effect_of_c, expected",
    [
        (
            ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 1 / n),
            CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.5, y_shift_per_unit_of_c=0.0),
        ),
        (ShiftsXOrY(x_shift_per_unit_of_c=UNDECLARED_SHIFT_AMOUNT), None),
        (ScalesX(), None),
        (None, None),
    ],
)
def test_the_shifts_take_the_test_problem_s_parameter_values(isolated_formula_registry, effect_of_c, expected):
    """The shifts evaluate a declared amount at the test problem's parameter values; an undeclared amount, a way that
    gives no shifts, and a formula without a declaration give None."""

    # --- arrange ----------------------
    class ShiftedLine(Formula):
        """This formula is the line ``x - c/n``, with a declaration of how it applies ``c`` that the test sets."""

        number = (99, 905)
        name = "Shifted line"
        params = (FormulaParam("n"),)
        jit = False

        @staticmethod
        def parametrized_fun(x: float, c: float, n: float) -> float:
            """Return ``x - c/n``."""
            return x - c / n

        def interval_bounds(self, n: float) -> tuple[float, float]:
            """Return the interval ``[-1, 1]``."""
            return (-1.0, 1.0)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return the single value ``n = 2``."""
            return (ParamProductGrid(axes=(ParamAxis("n", 2.0, 2.0, 1.0),)),)

    ShiftedLine.effect_of_c = effect_of_c
    problem = ShiftedLine().build_all_candidates()[0].calibrated(_C_RANGE)

    # --- act / assert -----------------
    assert compute_curve_shifts_per_unit_of_c(problem) == expected
