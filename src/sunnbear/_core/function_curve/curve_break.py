"""`FunctionCurveBreak` holds a point between 2 finite pieces of a test problem's curve where f is discontinuous."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


# ==================================================================================================
#  FunctionCurveBreakKind
# ==================================================================================================
class FunctionCurveBreakKind(StrEnum):
    """A `FunctionCurveBreakKind` names how f is discontinuous at a break between 2 finite pieces of a curve.

    `describe_function_curve` does not search for breaks, so it returns none; the kinds are defined so that a search
    for breaks can be added without a change to the schema of the result of `describe_function_curve`.
    """

    POLE = "pole"  # f grows without bound toward the break, on at least 1 side of it
    JUMP = "jump"  # f jumps between 2 finite values at the break


# ==================================================================================================
#  FunctionCurveBreak
# ==================================================================================================
class FunctionCurveBreak(BaseModel):
    """A `FunctionCurveBreak` holds a point between 2 finite pieces where f is discontinuous: a pole or a jump.

    Attributes:
        x: The x-value of the break, between the last point of the finite piece before it and the first point of the
            finite piece after it.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    x: float
    kind: FunctionCurveBreakKind
