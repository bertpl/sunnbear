"""This package describes a test problem's curve at 1 value of c, as pieces, the breaks between them, and its roots.

`describe_function_curve` evaluates the curve and returns a `FunctionCurveDescription`. A consumer reaches it through
`TestProblemInspection.describe_function_curve`, and the public module `sunnbear.inspect.problems` re-exports the types
of the description.

The description holds facts about the function only. Every choice of a plot, such as its y-range or how many points it
draws, is the caller's.
"""

from .curve_break import FunctionCurveBreak, FunctionCurveBreakKind
from .curve_piece import (
    FiniteFunctionCurvePiece,
    FunctionCurvePiece,
    FunctionCurvePieceKind,
    NonFiniteFunctionCurvePiece,
)
from .describe import describe_function_curve
from .description import FunctionCurveDescription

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
