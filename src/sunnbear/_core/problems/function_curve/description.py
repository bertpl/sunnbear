"""`FunctionCurveDescription` describes a test problem's curve at 1 value of c, in pieces and breaks."""

import itertools
from typing import Self

import numpy as np
from pydantic import BaseModel, ConfigDict, model_validator

from .curve_break import FunctionCurveBreak
from .piece import FiniteFunctionCurvePiece, FunctionCurvePiece, NonFiniteFunctionCurvePiece

# The steps of an even grid differ from ``(b - a) / n`` by rounding, so a step that meets the largest distance between 2
# points exactly can exceed it by a few units in the last place; the check allows this share on top.
_STEP_ROUNDING_SLACK = 1e-9


# ==================================================================================================
#  FunctionCurveDescription
# ==================================================================================================
class FunctionCurveDescription(BaseModel):
    """A `FunctionCurveDescription` describes a test problem's curve at 1 value of ``c`` over its interval.

    It checks these guarantees when it is built:

    - the pieces cover the interval from `a` to `b` in ascending order of x, without gaps: a non-finite piece shares
      each of its ends with the finite piece beside it, or with the interval;
    - 2 non-finite pieces never follow each other;
    - 2 consecutive points of a finite piece lie at most `x_resolution` apart, as a share of the interval's width;
    - exactly 1 break lies between 2 consecutive finite pieces, at most `x_resolution` from each of them, and none lies
      beside a non-finite piece; so no line between 2 points of a finite piece crosses a break.

    Attributes:
        a: The start of the test problem's interval.
        b: The end of the test problem's interval.
        c: The value of ``c`` of the curve.
        x_resolution: The largest distance between 2 consecutive points of a finite piece, as a share of ``b - a``.
        pieces: The pieces of the curve, in ascending order of x.
        breaks: The breaks between consecutive finite pieces, in ascending order of x.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    a: float
    b: float
    c: float
    x_resolution: float
    pieces: tuple[FunctionCurvePiece, ...]
    breaks: tuple[FunctionCurveBreak, ...]

    @model_validator(mode="after")
    def _check_guarantees(self) -> Self:
        """Refuse a description that breaks a guarantee of the class docstring.

        Raises:
            ValueError: If the interval or `x_resolution` is out of range, or the pieces or the breaks break a
                guarantee.
        """
        if not self.a < self.b:
            raise ValueError(f"The interval needs a < b (got a={self.a}, b={self.b}).")
        elif not 0.0 < self.x_resolution <= 1.0:
            raise ValueError(f"x_resolution must lie in (0, 1] (got {self.x_resolution}).")
        elif len(self.pieces) == 0:
            raise ValueError("A curve needs at least 1 piece.")
        else:
            self._check_pieces()
            self._check_breaks()
            return self

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @property
    def _max_step(self) -> float:
        """Return the largest distance in x between 2 consecutive points of a finite piece, with rounding's slack."""
        return self.x_resolution * (self.b - self.a) * (1.0 + _STEP_ROUNDING_SLACK)

    def _check_pieces(self) -> None:
        """Check that the pieces cover the interval without gaps, and that each finite piece's points lie close enough.

        Raises:
            ValueError: If a guarantee about the pieces does not hold.
        """
        if self.pieces[0].x_start != self.a or self.pieces[-1].x_end != self.b:
            raise ValueError(f"The pieces must cover the interval from {self.a} to {self.b}.")
        for left, right in itertools.pairwise(self.pieces):
            is_left_finite = isinstance(left, FiniteFunctionCurvePiece)
            is_right_finite = isinstance(right, FiniteFunctionCurvePiece)
            if not is_left_finite and not is_right_finite:
                raise ValueError(f"2 non-finite pieces follow each other at x = {left.x_end}.")
            elif (not is_left_finite or not is_right_finite) and left.x_end != right.x_start:
                raise ValueError(f"A non-finite piece must share its end at x = {left.x_end} with the piece beside it.")
        for piece in self.pieces:
            if isinstance(piece, FiniteFunctionCurvePiece) and np.any(np.diff(piece.x) > self._max_step):
                raise ValueError(
                    f"2 consecutive points of the piece starting at x = {piece.x_start} lie too far apart."
                )

    def _check_breaks(self) -> None:
        """Check that exactly 1 break lies between 2 consecutive finite pieces, close to each of them.

        Raises:
            ValueError: If a guarantee about the breaks does not hold.
        """
        finite_neighbors = [
            (left, right)
            for left, right in itertools.pairwise(self.pieces)
            if isinstance(left, FiniteFunctionCurvePiece) and isinstance(right, FiniteFunctionCurvePiece)
        ]
        if len(self.breaks) != len(finite_neighbors):
            raise ValueError(
                f"{len(finite_neighbors)} pairs of consecutive finite pieces need 1 break each; got {len(self.breaks)}."
            )
        for curve_break, (left, right) in zip(self.breaks, finite_neighbors, strict=True):
            if not left.x_end <= curve_break.x <= right.x_start:
                raise ValueError(f"The break at x = {curve_break.x} must lie between its 2 finite pieces.")
            elif curve_break.x - left.x_end > self._max_step or right.x_start - curve_break.x > self._max_step:
                raise ValueError(f"The break at x = {curve_break.x} lies too far from a finite piece beside it.")

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_grid_values(
        cls, *, a: float, b: float, c: float, x_resolution: float, grid_x: np.ndarray, grid_y: np.ndarray
    ) -> Self:
        """Return the description of a curve evaluated at the x-values `grid_x`, without breaks.

        Each run of consecutive finite values becomes a finite piece, and each run of values that are not finite a
        non-finite piece between the finite points beside it.

        Args:
            a: The start of the interval, equal to the first x-value.
            b: The end of the interval, equal to the last x-value.
            c: The value of ``c`` of the curve.
            x_resolution: The largest distance between 2 consecutive x-values, as a share of ``b - a``.
            grid_x: The x-values, in ascending order.
            grid_y: The value of f at each x-value, NaN where f raises or has no finite value.
        """
        is_finite = np.isfinite(grid_y)
        pieces: list[FiniteFunctionCurvePiece | NonFiniteFunctionCurvePiece] = []
        for is_run_finite, run in itertools.groupby(range(len(grid_x)), key=lambda idx: bool(is_finite[idx])):
            idxs = list(run)
            if is_run_finite:
                pieces.append(
                    FiniteFunctionCurvePiece(
                        x=tuple(float(grid_x[idx]) for idx in idxs), y=tuple(float(grid_y[idx]) for idx in idxs)
                    )
                )
            else:
                # the stretch runs between the finite points beside it, or to the end of the interval
                pieces.append(
                    NonFiniteFunctionCurvePiece(
                        x_start=float(grid_x[max(idxs[0] - 1, 0)]),
                        x_end=float(grid_x[min(idxs[-1] + 1, len(grid_x) - 1)]),
                    )
                )
        return cls(a=a, b=b, c=c, x_resolution=x_resolution, pieces=tuple(pieces), breaks=())
