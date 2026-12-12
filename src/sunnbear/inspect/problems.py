"""This module re-exports the functions that describe a test problem's curve and give a benchmark run's values of c.

`describe_function_curve` describes the curve at 1 value of c:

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
    "describe_function_curve",
]
