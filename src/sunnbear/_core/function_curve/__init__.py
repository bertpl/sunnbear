"""This package describes a test problem's curve at 1 value of c, as pieces, the breaks between them, and its roots.

`describe_function_curve` evaluates the curve and returns a `FunctionCurveDescription`. The package also re-exports
`compute_c_values_of_mc_tuples` from the benchmark protocol, which returns the values of c at which a benchmark run
evaluates a test problem's function, so that a caller can describe the curve at each of them.

`compute_curve_shifts_per_unit_of_c` returns how far the curve moves per unit of c, or None where the test problem's
formula declares no shifts. The public module `sunnbear.inspect.problems` re-exports this package's names, and its
docstring describes each of them.

The description holds facts about the function only. Every choice of a plot, such as its y-range or how many points it
draws, is the caller's.
"""

from sunnbear._core.benchmark.protocol import compute_c_values_of_mc_tuples

from .curve_break import FunctionCurveBreak, FunctionCurveBreakKind
from .curve_piece import (
    FiniteFunctionCurvePiece,
    FunctionCurvePiece,
    FunctionCurvePieceKind,
    NonFiniteFunctionCurvePiece,
)
from .curve_shifts import compute_curve_shifts_per_unit_of_c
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
    "compute_c_values_of_mc_tuples",
    "compute_curve_shifts_per_unit_of_c",
    "describe_function_curve",
]
