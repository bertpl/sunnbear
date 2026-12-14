"""`TestProblemInspection` gathers what a reader sees of a calibrated test problem."""

import numpy as np
import pytest

from sunnbear._core.benchmark.protocol import MCSolveSettings, compute_c_values_of_mc_tuples
from sunnbear._core.function_curve import describe_function_curve
from sunnbear._core.inspection import FormulaInspection, TestProblemInspection
from sunnbear._core.problems.core import CRange
from sunnbear._core.problems.presentation import CurveShiftsPerUnitOfC
from tests.problems.helpers.example_formulas import ExampleCubic

_C_RANGE = CRange(c_min=-0.5, c_max=0.5)


@pytest.fixture
def inspection() -> TestProblemInspection:
    """Return the inspection of the last candidate of `ExampleCubic`, at ``p1 = 1``, calibrated to `_C_RANGE`."""
    return TestProblemInspection(ExampleCubic().build_all_candidates()[-1].calibrated(_C_RANGE))


def test_inspection_gives_its_test_problem_and_its_formula_s_inspection(inspection):
    """The inspection gives its test problem, and the inspection of that test problem's formula."""
    # --- act / assert -----------------
    assert inspection.problem.c_range == _C_RANGE
    assert isinstance(inspection.formula_inspection, FormulaInspection)
    assert inspection.formula_inspection.formula is inspection.problem.formula


def test_inspection_gives_the_latex_and_the_curve_shifts_at_its_parameter_values(inspection):
    """The LaTeX with values and the curve shifts are those of the formula's inspection at the test problem's values."""
    # --- act / assert -----------------
    assert inspection.latex_with_values.display == r"f(\x, \c) = \x^3 - \prm{p1}{1} \x - \c"
    assert inspection.curve_shifts_per_unit_of_c == CurveShiftsPerUnitOfC(
        x_shift_per_unit_of_c=0.0, y_shift_per_unit_of_c=-1.0
    )


@pytest.mark.parametrize(
    "attribute_name, compute_values_of_mc_tuples",
    [
        ("c_values_of_mc_tuples", compute_c_values_of_mc_tuples),
        ("xtols_of_mc_tuples", lambda problem: MCSolveSettings.from_test_problem_with_defaults(problem).xtols),
    ],
)
def test_inspection_gives_the_values_of_the_benchmark_protocol(inspection, attribute_name, compute_values_of_mc_tuples):
    """The values of ``c`` and of `xtol` of the Monte Carlo tuples are the benchmark protocol's values."""
    # --- act / assert -----------------
    np.testing.assert_array_equal(getattr(inspection, attribute_name), compute_values_of_mc_tuples(inspection.problem))


@pytest.mark.parametrize("c_and_mc_tuple_index", [{"c": 0.25}, {"mc_tuple_index": 3}])
def test_inspection_describes_the_curve(inspection, c_and_mc_tuple_index):
    """The curve description is the one of `describe_function_curve`, at a value of ``c`` or at a tuple's ``c``."""
    # --- act --------------------------
    description = inspection.describe_function_curve(x_start=-3.0, x_end=3.0, x_resolution=0.1, **c_and_mc_tuple_index)

    # --- assert -----------------------
    assert description == describe_function_curve(
        inspection.problem, x_start=-3.0, x_end=3.0, x_resolution=0.1, **c_and_mc_tuple_index
    )
