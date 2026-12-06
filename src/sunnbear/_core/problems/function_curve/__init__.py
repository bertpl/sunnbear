"""This package describes a test problem's curve at 1 value of c, as pieces and the breaks between them.

- `describe_function_curve` evaluates the curve and returns a `FunctionCurveDescription`;
- a `FunctionCurveDescription` holds the curve's pieces and the breaks between them;
- a piece is a `FiniteFunctionCurvePiece`, which holds points, or a `NonFiniteFunctionCurvePiece`, which holds a
  stretch where f has no finite value; its field `kind`, a `FunctionCurvePieceKind`, tells them apart;
- a `FunctionCurveBreak` holds a point where the curve breaks between 2 consecutive finite pieces, with its
  `FunctionCurveBreakKind`.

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
