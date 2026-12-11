"""`FunctionCurveRoot` holds a root of a test problem's curve: an x-value where f changes sign."""

from pydantic import BaseModel, ConfigDict


# ==================================================================================================
#  FunctionCurveRoot
# ==================================================================================================
class FunctionCurveRoot(BaseModel):
    """A `FunctionCurveRoot` holds a root of a test problem's curve: an x-value where f changes sign.

    `FunctionCurveDescription.roots` states how each root is found from the curve's points.

    Attributes:
        x: The x-value of the root, as close as the curve's points locate it.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    x: float
