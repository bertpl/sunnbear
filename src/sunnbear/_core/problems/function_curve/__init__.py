"""This package describes a test problem's curve at 1 value of c, as pieces, the breaks between them, and its roots.

`describe_function_curve` evaluates the curve and returns a `FunctionCurveDescription`. The public module
`sunnbear.inspect.problems` re-exports this package's names, and its docstring describes each of them.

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
from .curve_root import FunctionCurveRoot
from .describe import describe_function_curve
from .description import FunctionCurveDescription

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
