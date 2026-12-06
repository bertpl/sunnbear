"""This package describes a test problem's curve at 1 value of c, as pieces and the breaks between them.

- `describe_function_curve` evaluates the curve and returns a `FunctionCurveDescription`;
- a `FunctionCurveDescription` holds the curve's pieces, each a `FiniteFunctionCurvePiece` with points or a
  `NonFiniteFunctionCurvePiece` for a stretch where f has no finite value, told apart by their `FunctionCurvePieceKind`,
  and the `FunctionCurveBreak` between 2 consecutive finite pieces, each with its `FunctionCurveBreakKind`.

The description holds facts about the function only. Every choice of a plot, such as its y-range or how many points it
draws, is the caller's.
"""

from .curve_break import FunctionCurveBreak, FunctionCurveBreakKind
from .describe import describe_function_curve
from .description import FunctionCurveDescription
from .piece import FiniteFunctionCurvePiece, FunctionCurvePiece, FunctionCurvePieceKind, NonFiniteFunctionCurvePiece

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
