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

`compute_curve_shifts_per_unit_of_c` returns a `CurveShiftsPerUnitOfC` where the test problem's formula declares how far
its curve moves per unit of c, and None elsewhere.

With those shifts, the curve at each value of c that `compute_c_values_of_mc_tuples` returns is the curve at ``c = 0``
moved by c times the shifts, so 1 description of the curve at ``c = 0`` is enough to draw the curve at every one of
those values of c.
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

__all__ = [
    "FiniteFunctionCurvePiece",
    "FunctionCurveBreak",
    "FunctionCurveBreakKind",
    "FunctionCurveDescription",
    "FunctionCurvePiece",
    "FunctionCurvePieceKind",
    "NonFiniteFunctionCurvePiece",
    "compute_c_values_of_mc_tuples",
    "compute_curve_shifts_per_unit_of_c",
    "describe_function_curve",
]
