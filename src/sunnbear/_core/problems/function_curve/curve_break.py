"""`FunctionCurveBreak` holds a point where a test problem's curve breaks between 2 finite pieces."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


# ==================================================================================================
#  FunctionCurveBreakKind
# ==================================================================================================
class FunctionCurveBreakKind(StrEnum):
    """A `FunctionCurveBreakKind` names how a test problem's curve breaks between 2 finite pieces.

    `describe_function_curve` does not search for breaks, so it returns none; the kinds are defined so that a search
    for breaks can be added without a change to the schema of its result.
    """

    POLE = "pole"  # f grows without bound toward the break, on at least 1 side of it
    JUMP = "jump"  # f jumps between 2 finite values at the break


# ==================================================================================================
#  FunctionCurveBreak
# ==================================================================================================
class FunctionCurveBreak(BaseModel):
    """A `FunctionCurveBreak` holds a point where a test problem's curve breaks between 2 finite pieces.

    Attributes:
        x: The x-value of the break, between the last point of the finite piece before it and the first point of the
            finite piece after it.
        kind: How the curve breaks there.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    x: float
    kind: FunctionCurveBreakKind
