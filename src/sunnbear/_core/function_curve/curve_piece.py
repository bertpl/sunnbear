"""Each piece of a test problem's curve is finite and holds its points, or non-finite and holds only its ends."""

import itertools
from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


# ==================================================================================================
#  FunctionCurvePieceKind
# ==================================================================================================
class FunctionCurvePieceKind(StrEnum):
    """A `FunctionCurvePieceKind` says whether a piece of a curve is finite or non-finite, and so which class it has."""

    FINITE = "finite"
    NON_FINITE = "non_finite"


# ==================================================================================================
#  FiniteFunctionCurvePiece
# ==================================================================================================
class FiniteFunctionCurvePiece(BaseModel):
    """A `FiniteFunctionCurvePiece` holds points of a test problem's curve, at each of which f has a finite value.

    The piece starts at its first x-value and ends at its last; it may hold a single point.

    Attributes:
        kind: Always `FunctionCurvePieceKind.FINITE`; it tells this class apart from `NonFiniteFunctionCurvePiece`.
        x: The x-values of the points, in ascending order.
        y: The value of f at each x-value.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    kind: Literal[FunctionCurvePieceKind.FINITE] = FunctionCurvePieceKind.FINITE
    x: tuple[float, ...]
    y: tuple[float, ...]

    @model_validator(mode="after")
    def _check_points(self) -> Self:
        """Refuse a piece without points, with x and y of different lengths, or with x-values that do not ascend.

        Raises:
            ValueError: If the piece breaks 1 of these rules.
        """
        if len(self.x) == 0:
            raise ValueError("A finite piece needs at least 1 point.")
        elif len(self.x) != len(self.y):
            raise ValueError(f"A finite piece needs 1 value of f per x-value (got {len(self.x)} and {len(self.y)}).")
        elif any(left >= right for left, right in itertools.pairwise(self.x)):
            raise ValueError("The x-values of a finite piece must ascend.")
        else:
            return self

    @property
    def x_start(self) -> float:
        """Return the x-value at which the piece starts: its first point's."""
        return self.x[0]

    @property
    def x_end(self) -> float:
        """Return the x-value at which the piece ends: its last point's."""
        return self.x[-1]


# ==================================================================================================
#  NonFiniteFunctionCurvePiece
# ==================================================================================================
class NonFiniteFunctionCurvePiece(BaseModel):
    """A `NonFiniteFunctionCurvePiece` holds a stretch of a test problem's curve where f has no finite value.

    f has no finite value, or raises an exception, at every x-value that was evaluated inside the stretch, from
    `x_start` to `x_end`.

    Each end of the stretch is either an end of the x-range that the `FunctionCurveDescription` describes, where f has
    no finite value either, or the x-value of the nearest point of the finite piece beside the stretch.

    Attributes:
        kind: Always `FunctionCurvePieceKind.NON_FINITE`; it tells this class apart from `FiniteFunctionCurvePiece`.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    kind: Literal[FunctionCurvePieceKind.NON_FINITE] = FunctionCurvePieceKind.NON_FINITE
    x_start: float
    x_end: float

    @model_validator(mode="after")
    def _check_ends(self) -> Self:
        """Refuse a stretch whose ends are reversed or equal.

        Raises:
            ValueError: If `x_start` is not below `x_end`.
        """
        if not self.x_start < self.x_end:
            raise ValueError(f"A non-finite piece needs x_start < x_end (got {self.x_start} and {self.x_end}).")
        else:
            return self


# `FunctionCurvePiece` is a piece of a test problem's curve of either kind; pydantic picks a piece's class from the
# piece's field `kind`.
FunctionCurvePiece = Annotated[FiniteFunctionCurvePiece | NonFiniteFunctionCurvePiece, Field(discriminator="kind")]
