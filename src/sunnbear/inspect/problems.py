"""This module re-exports `describe_function_curve`, which describes a test problem's curve at 1 value of c.

- `describe_function_curve` returns a `FunctionCurveDescription`: the curve's pieces, the breaks between them, and
  its roots;
- a piece is a `FiniteFunctionCurvePiece`, which holds points, or a `NonFiniteFunctionCurvePiece`, which holds a
  stretch where f has no finite value; `FunctionCurvePiece` is the type of either, and the field `kind` of each piece,
  a `FunctionCurvePieceKind`, tells the 2 classes apart;
- a `FunctionCurveBreak` holds a point between 2 consecutive finite pieces where f is discontinuous, with its
  `FunctionCurveBreakKind`;
- a `FunctionCurveRoot` holds an x-value where f changes sign.

What the description guarantees is described in the docstring of `FunctionCurveDescription`.
"""

from sunnbear._core.problems.function_curve import (
    FiniteFunctionCurvePiece,
    FunctionCurveBreak,
    FunctionCurveBreakKind,
    FunctionCurveDescription,
    FunctionCurvePiece,
    FunctionCurvePieceKind,
    FunctionCurveRoot,
    NonFiniteFunctionCurvePiece,
    describe_function_curve,
)

__all__ = [
    "FiniteFunctionCurvePiece",
    "FunctionCurveBreak",
    "FunctionCurveBreakKind",
    "FunctionCurveDescription",
    "FunctionCurvePiece",
    "FunctionCurvePieceKind",
    "FunctionCurveRoot",
    "NonFiniteFunctionCurvePiece",
    "describe_function_curve",
]
