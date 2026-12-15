"""`FunctionCurveDescription` describes a test problem's curve at 1 value of c, in pieces, breaks and roots."""

import itertools
import math
from typing import Self

import numpy as np
from pydantic import BaseModel, ConfigDict, computed_field, model_validator

from sunnbear._core.problems.core import XFun
from sunnbear._core.utils.even_grid import evaluate_on_even_grid

from .curve_break import FunctionCurveBreak
from .curve_piece import FiniteFunctionCurvePiece, FunctionCurvePiece, NonFiniteFunctionCurvePiece

# Rounding can make a step of an even grid slightly longer than `x_resolution * (b - a)`, the largest distance allowed
# between 2 consecutive points of a finite piece. The check of that distance adds 2 margins to it, because the rounding
# has 2 sources:
# - the computation of the step, whose error is relative to the step: `_STEP_ROUNDING_REL_TOL`;
# - the rounding of each x-value to a float, whose error depends on the size of x and not on the step, so its error
#   exceeds a margin relative to the step once the step is small enough compared with x:
#   `_X_ROUNDING_TOL_IN_FLOAT_SPACINGS`.
_STEP_ROUNDING_REL_TOL = 1e-9
# The unit of this margin is the spacing between neighboring floats at the largest absolute x from `x_start` to `x_end`.
# Rounding each of the 2 x-values of a step to a float changes the step by at most 1 such spacing; the margin of 4 also
# covers the rounding in the computation of each x-value.
_X_ROUNDING_TOL_IN_FLOAT_SPACINGS = 4


# ==================================================================================================
#  FunctionCurveDescription
# ==================================================================================================
class FunctionCurveDescription(BaseModel):
    """A `FunctionCurveDescription` describes a test problem's curve at 1 value of ``c`` over the described x-range.

    The described x-range runs from `x_start` to `x_end`. It may be the test problem's interval, from `a` to `b`, or be
    wider or narrower than it, or lie elsewhere. Outside the interval, f was never validated: sunnbear validates a test
    problem only over its interval.

    It checks these guarantees when it is built:

    - the pieces cover the described x-range in ascending order of x: each end of a non-finite piece is the end of the
      finite piece beside it, or `x_start` or `x_end`, and only a break separates 2 consecutive finite pieces;
    - no 2 non-finite pieces follow each other;
    - in a finite piece, 2 consecutive points lie at most `x_resolution` apart, as a fraction of the interval's width;
    - exactly 1 break lies between 2 consecutive finite pieces, at most `x_resolution` from each of them, and none lies
      beside a non-finite piece; so a plot that joins the consecutive points of each finite piece with lines never
      draws a line across a break.

    Its roots are computed from its pieces, by the rules of `roots`, so they need no check; a `roots` key in the input
    is ignored, so that a dumped description can be read back.

    Attributes:
        a: The start of the test problem's interval.
        b: The end of the test problem's interval.
        c: The value of ``c`` at which the curve is described.
        x_start: The start of the described x-range.
        x_end: The end of the described x-range.
        x_resolution: The largest distance between 2 consecutive points of a finite piece, as a fraction of ``b - a``.
        pieces: The pieces of the curve, in ascending order of x.
        breaks: The breaks between consecutive finite pieces, in ascending order of x.
    """

    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    a: float
    b: float
    c: float
    x_start: float
    x_end: float
    x_resolution: float
    pieces: tuple[FunctionCurvePiece, ...]
    breaks: tuple[FunctionCurveBreak, ...]

    @model_validator(mode="after")
    def _check_guarantees(self) -> Self:
        """Refuse a description that breaks a guarantee of the class docstring.

        Raises:
            ValueError: If the interval, the described x-range or `x_resolution` is out of range, or the pieces or
                the breaks violate a guarantee.
        """
        if not self.a < self.b:
            raise ValueError(f"The interval needs a < b (got a={self.a}, b={self.b}).")
        elif not self.x_start < self.x_end:
            raise ValueError(f"The described x-range needs x_start < x_end (got {self.x_start}..{self.x_end}).")
        elif not 0.0 < self.x_resolution <= 1.0:
            raise ValueError(f"x_resolution must lie in (0, 1] (got {self.x_resolution}).")
        elif len(self.pieces) == 0:
            raise ValueError("A curve needs at least 1 piece.")
        else:
            self._check_pieces()
            self._check_breaks()
            return self

    @model_validator(mode="before")
    @classmethod
    def _drop_dumped_roots(cls, data: object) -> object:
        """Drop the key ``roots`` from the input, so that a dumped description can be read back.

        The model forbids extra keys, and pydantic counts the computed field `roots` in the input as one. The roots are
        computed again from the pieces.
        """
        if isinstance(data, dict) and "roots" in data:
            return {key: value for key, value in data.items() if key != "roots"}
        else:
            return data

    # --------------------------------------------------------------------------
    #  Roots
    # --------------------------------------------------------------------------
    @computed_field
    @property
    def roots(self) -> tuple[float, ...]:
        """Return the roots of the curve, in ascending order of x: the x-values where f changes sign.

        A root is a change of f's sign, because a bracketing solver finds only such a root; an x-value where f is
        exactly 0 but has the same sign on both sides is no root.

        Within each finite piece, 1 root lies between each pair of points where f has opposite signs, if f is exactly 0
        at every point between the 2 points of that pair:

        - between 2 consecutive points, the root lies where the straight line between them crosses 0, so a plot that
          joins the points with straight lines passes through it;
        - across a run of consecutive points where f is exactly 0, the root lies in the middle of that run, which for
          a run of 1 point is that point.

        At the ends of the described x-range, 2 rules apply:

        - where the described x-range starts at `a` or ends at `b`, an exact 0 of f there is a root, because a
          bracketing interval with f exactly 0 at an end holds a root at that end;
        - at an end of the described x-range other than `a` or `b`, an exact 0 of f is no root, because f beyond
          that end is not described, so no sign change shows there.

        A sign change across a non-finite piece is no root, because f has no value there.

        When 2 roots of f lie between the same 2 consecutive points, f has the same sign at both points, so neither
        root is found: `roots` need not hold every root of f.
        """
        return tuple(
            root_x
            for piece in self.pieces
            if isinstance(piece, FiniteFunctionCurvePiece)
            for root_x in self._find_roots_in_piece(piece)
        )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @property
    def _max_step(self) -> float:
        """Return the largest distance in x between 2 consecutive points of a finite piece.

        The distance includes the margins `_STEP_ROUNDING_REL_TOL` and `_X_ROUNDING_TOL_IN_FLOAT_SPACINGS` for rounding.
        """
        max_step_without_x_rounding = self.x_resolution * (self.b - self.a) * (1.0 + _STEP_ROUNDING_REL_TOL)
        float_spacing = float(np.spacing(max(abs(self.x_start), abs(self.x_end))))
        return max_step_without_x_rounding + _X_ROUNDING_TOL_IN_FLOAT_SPACINGS * float_spacing

    def _find_roots_in_piece(self, piece: FiniteFunctionCurvePiece) -> list[float]:
        """Return the x-values of the roots in the finite piece `piece`, in ascending order, by the rules of `roots`."""
        x, y = piece.x, piece.y
        root_xs: list[float] = []
        if y[0] == 0.0 and piece.x_start == self.x_start == self.a:
            root_xs.append(self.a)
        signs = np.sign(y)
        nonzero_idxs = np.flatnonzero(signs != 0.0).tolist()
        for left_idx, right_idx in itertools.pairwise(nonzero_idxs):
            if signs[left_idx] != signs[right_idx]:
                if right_idx == left_idx + 1:
                    # The line between the 2 points crosses 0 at this fraction of the way from the left point. The
                    # fraction is computed from the ratio of the 2 values, because their difference can overflow.
                    fraction = 1.0 / (1.0 + abs(y[right_idx] / y[left_idx]))
                    root_xs.append(x[left_idx] + fraction * (x[right_idx] - x[left_idx]))
                else:
                    root_xs.append(0.5 * (x[left_idx + 1] + x[right_idx - 1]))
        if y[-1] == 0.0 and piece.x_end == self.x_end == self.b:
            root_xs.append(self.b)
        return root_xs

    def _check_pieces(self) -> None:
        """Check that the pieces cover the described x-range without gaps, and that finite pieces have close points.

        Raises:
            ValueError: If a guarantee about the pieces does not hold.
        """
        if self.pieces[0].x_start != self.x_start or self.pieces[-1].x_end != self.x_end:
            raise ValueError(f"The pieces must cover the described x-range from {self.x_start} to {self.x_end}.")
        for left, right in itertools.pairwise(self.pieces):
            is_left_finite = isinstance(left, FiniteFunctionCurvePiece)
            is_right_finite = isinstance(right, FiniteFunctionCurvePiece)
            if not is_left_finite and not is_right_finite:
                raise ValueError(f"Non-finite pieces must not follow each other, as 2 do at x = {left.x_end}.")
            elif (not is_left_finite or not is_right_finite) and left.x_end != right.x_start:
                raise ValueError(f"A non-finite piece must share its end at x = {left.x_end} with the piece beside it.")
        for piece in self.pieces:
            if isinstance(piece, FiniteFunctionCurvePiece) and np.any(np.diff(piece.x) > self._max_step):
                raise ValueError(
                    f"The piece starting at x = {piece.x_start} has 2 consecutive points that lie too far apart."
                )

    def _check_breaks(self) -> None:
        """Check that exactly 1 break lies between 2 consecutive finite pieces, close to each of them.

        Raises:
            ValueError: If a guarantee about the breaks does not hold.
        """
        finite_piece_pairs = [
            (left, right)
            for left, right in itertools.pairwise(self.pieces)
            if isinstance(left, FiniteFunctionCurvePiece) and isinstance(right, FiniteFunctionCurvePiece)
        ]
        if len(self.breaks) != len(finite_piece_pairs):
            raise ValueError(
                f"The {len(finite_piece_pairs)} pairs of consecutive finite pieces need 1 break each; "
                f"got {len(self.breaks)}."
            )
        for curve_break, (left, right) in zip(self.breaks, finite_piece_pairs, strict=True):
            if not left.x_end <= curve_break.x <= right.x_start:
                raise ValueError(f"The break at x = {curve_break.x} must lie between its 2 finite pieces.")
            elif curve_break.x - left.x_end > self._max_step or right.x_start - curve_break.x > self._max_step:
                raise ValueError(f"The break at x = {curve_break.x} lies too far from a finite piece beside it.")

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_x_fun(
        cls,
        x_fun: XFun,
        *,
        a: float,
        b: float,
        c: float,
        x_start: float | None = None,
        x_end: float | None = None,
        x_resolution: float,
    ) -> Self:
        """Return the description of the curve of `x_fun` over the described x-range, without breaks.

        `x_fun` is evaluated on an even grid from `x_start` to `x_end` whose steps are at most
        ``x_resolution * (b - a)`` long, and the grid points become pieces:

        - each run of consecutive finite values becomes a finite piece;
        - each run of values that are not finite becomes a non-finite piece that reaches to the finite point beside it
          on each side, or to the end of the described x-range.

        When the described x-range is wider than the interval, the grid need not pass through `a` and `b`.

        Args:
            x_fun: f at the value `c`, as a function of x.
            a: The start of the interval.
            b: The end of the interval.
            c: The value of ``c`` at which `x_fun` evaluates f; the description records it and does not check it
                against `x_fun`.
            x_start: The start of the described x-range, which may lie outside the interval; by default `a`.
            x_end: The end of the described x-range, which may lie outside the interval; by default `b`.
            x_resolution: The largest distance between 2 consecutive points of a finite piece, as a fraction of
                ``b - a``; above 0 and at most 1.

        Raises:
            ValueError: If `x_start` or `x_end` is not finite, or ``x_start >= x_end``, or if `x_resolution` does not
                lie in (0, 1].
        """
        if x_start is None:
            x_start = a
        if x_end is None:
            x_end = b
        if not (math.isfinite(x_start) and math.isfinite(x_end) and x_start < x_end):
            raise ValueError(f"The described x-range needs finite x_start < x_end (got {x_start}..{x_end}).")
        elif not 0.0 < x_resolution <= 1.0:
            raise ValueError(f"x_resolution must lie in (0, 1] (got {x_resolution}).")
        else:
            # The width of the described x-range is divided by the interval's width first: when the described x-range
            # is the interval, that quotient is exactly 1, so rounding cannot add a step to the ceil(1 / x_resolution)
            # steps of the grid over the interval.
            n_intervals = math.ceil((x_end - x_start) / (b - a) / x_resolution)
            grid_x, grid_y = evaluate_on_even_grid(x_fun, x_min=x_start, x_max=x_end, n_intervals=n_intervals)
            is_finite = np.isfinite(grid_y)
            pieces: list[FunctionCurvePiece] = []
            for is_run_finite, run in itertools.groupby(range(len(grid_x)), key=lambda idx: bool(is_finite[idx])):
                idxs = list(run)
                if is_run_finite:
                    pieces.append(
                        FiniteFunctionCurvePiece(
                            x=tuple(float(grid_x[idx]) for idx in idxs), y=tuple(float(grid_y[idx]) for idx in idxs)
                        )
                    )
                else:
                    # the stretch runs between the finite points beside it, or to the end of the described x-range
                    pieces.append(
                        NonFiniteFunctionCurvePiece(
                            x_start=float(grid_x[max(idxs[0] - 1, 0)]),
                            x_end=float(grid_x[min(idxs[-1] + 1, len(grid_x) - 1)]),
                        )
                    )
            return cls(
                a=a, b=b, c=c, x_start=x_start, x_end=x_end, x_resolution=x_resolution, pieces=tuple(pieces), breaks=()
            )
