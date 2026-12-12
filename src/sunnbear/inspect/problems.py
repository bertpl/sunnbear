"""This module re-exports the functions that describe a test problem's curve and give a benchmark run's values of c.

- `describe_function_curve` returns a `FunctionCurveDescription`: the curve's pieces, the breaks between them, and
  its roots;
- a piece is a `FiniteFunctionCurvePiece`, which holds points, or a `NonFiniteFunctionCurvePiece`, which holds a
  stretch where f has no finite value; `FunctionCurvePiece` is the type of either, and the field `kind` of each piece,
  a `FunctionCurvePieceKind`, tells the 2 classes apart;
- a `FunctionCurveBreak` holds a point between 2 consecutive finite pieces where f is discontinuous, with its
  `FunctionCurveBreakKind`.

What the description guarantees is described in the docstring of `FunctionCurveDescription`.

`compute_c_values_of_mc_tuples` returns the values of c with which a benchmark run evaluates f, 1 per tuple, in the
order in which `describe_function_curve`'s `mc_tuple_index` counts the tuples.

`compute_curve_shifts_per_unit_of_c` returns a `CurveShiftsPerUnitOfC` where the presentation of the test problem's
formula declares how far its curve moves per unit of c, and None elsewhere.

With those shifts, the curve at each value of c that `compute_c_values_of_mc_tuples` returns is the curve at ``c = 0``
moved by c times the shifts, ``f(x, c) = f(x - x_shift_per_unit_of_c*c, 0) + y_shift_per_unit_of_c*c``, where a
positive shift moves the curve right or up. So 1 description of the curve at ``c = 0`` is enough to draw the curve at
every one of those values of c, if its `x_start` and `x_end` widen the interval ``[a, b]`` to span from the smallest
``a - x_shift_per_unit_of_c*c`` to the largest ``b - x_shift_per_unit_of_c*c`` over those values of c.

The module also re-exports `FormulaLatex` and `ParamDescription`, the types that the methods of `FormulaPresentation`
return; `sunnbear.inspect.presentation` re-exports `FormulaPresentation` itself. `FormulaLatex` holds a formula's math
as LaTeX, with its parameters' symbols or with a test problem's values, and `ParamDescription` holds what a reader sees
of 1 parameter.
"""

from sunnbear._core.function_curve import (
    FiniteFunctionCurvePiece,
    FunctionCurveBreak,
    FunctionCurveBreakKind,
    FunctionCurveDescription,
    FunctionCurvePiece,
    FunctionCurvePieceKind,
    NonFiniteFunctionCurvePiece,
    compute_c_values_of_mc_tuples,
    compute_curve_shifts_per_unit_of_c,
    describe_function_curve,
)
from sunnbear._core.problems.presentation import CurveShiftsPerUnitOfC, FormulaLatex, ParamDescription

__all__ = [
    "CurveShiftsPerUnitOfC",
    "FiniteFunctionCurvePiece",
    "FormulaLatex",
    "FunctionCurveBreak",
    "FunctionCurveBreakKind",
    "FunctionCurveDescription",
    "FunctionCurvePiece",
    "FunctionCurvePieceKind",
    "NonFiniteFunctionCurvePiece",
    "ParamDescription",
    "compute_c_values_of_mc_tuples",
    "compute_curve_shifts_per_unit_of_c",
    "describe_function_curve",
]
