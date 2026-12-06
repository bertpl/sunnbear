"""This module re-exports `describe_function_curve`, which describes a test problem's curve at 1 value of c.

- `describe_function_curve` returns a `FunctionCurveDescription`: the curve's pieces and the breaks between them;
- a piece is a `FiniteFunctionCurvePiece`, which holds points, or a `NonFiniteFunctionCurvePiece`, which holds a
  stretch where f has no finite value; `FunctionCurvePiece` is the type of either, and its field `kind`, a
  `FunctionCurvePieceKind`, tells them apart;
- a `FunctionCurveBreak` holds a point where the curve breaks between 2 finite pieces, with its
  `FunctionCurveBreakKind`.

What the description guarantees is described in the docstring of `FunctionCurveDescription`.
"""

from sunnbear._core.problems.function_curve import (
    FiniteFunctionCurvePiece,
    FunctionCurveBreak,
    FunctionCurveBreakKind,
    FunctionCurveDescription,
    FunctionCurvePiece,
    FunctionCurvePieceKind,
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
    "NonFiniteFunctionCurvePiece",
    "describe_function_curve",
]
