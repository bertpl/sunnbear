"""`FunctionCurveDescription` and its pieces refuse to be built when they break a guarantee."""

import pytest
from pydantic import ValidationError

from sunnbear._core.problems.function_curve import (
    FiniteFunctionCurvePiece,
    FunctionCurveBreak,
    FunctionCurveBreakKind,
    FunctionCurveDescription,
    NonFiniteFunctionCurvePiece,
)


def _finite(*x: float) -> FiniteFunctionCurvePiece:
    """Return a finite piece at the x-values `x`, with the value 1 at each."""
    return FiniteFunctionCurvePiece(x=x, y=(1.0,) * len(x))


def _non_finite(x_start: float, x_end: float) -> NonFiniteFunctionCurvePiece:
    """Return a non-finite piece from `x_start` to `x_end`."""
    return NonFiniteFunctionCurvePiece(x_start=x_start, x_end=x_end)


def _jump(x: float) -> FunctionCurveBreak:
    """Return a jump at `x`."""
    return FunctionCurveBreak(x=x, kind=FunctionCurveBreakKind.JUMP)


def _description(pieces, breaks=(), x_resolution: float = 0.5, b: float = 2.0) -> FunctionCurveDescription:
    """Return a description on ``[0, b]`` at ``c = 0``; with b = 2, `x_resolution` 0.5 allows steps of up to 1."""
    return FunctionCurveDescription(a=0.0, b=b, c=0.0, x_resolution=x_resolution, pieces=pieces, breaks=breaks)


def test_description_accepts_every_kind_of_neighbor():
    """Finite pieces with a break between them, and non-finite pieces whose ends are a neighbor's end or a or b,
    build a description."""
    # --- act --------------------------
    description = _description(
        pieces=(_non_finite(0.0, 0.5), _finite(0.5, 1.0), _finite(1.5, 1.75), _non_finite(1.75, 2.0)),
        breaks=(_jump(1.25),),
    )

    # --- assert -----------------------
    assert len(description.pieces) == 4


@pytest.mark.parametrize(
    "pieces, breaks, x_resolution, b, match",
    [
        ((_finite(0.0),), (), 0.5, 0.0, "a < b"),
        ((_finite(0.0, 1.0, 2.0),), (), 0.0, 2.0, "x_resolution"),
        ((), (), 0.5, 2.0, "at least 1 piece"),
        ((_finite(0.5, 1.5, 2.0),), (), 0.5, 2.0, "cover the interval"),
        ((_finite(0.0, 1.0, 1.5),), (), 0.5, 2.0, "cover the interval"),
        ((_finite(0.0, 1.5, 2.0),), (), 0.5, 2.0, "too far apart"),
        ((_non_finite(0.0, 1.0), _non_finite(1.0, 2.0)), (), 0.5, 2.0, "follow each other"),
        ((_finite(0.0, 1.0), _non_finite(1.5, 2.0)), (), 0.5, 2.0, "share its end"),
        ((_finite(0.0, 1.0), _finite(1.5, 2.0)), (), 0.5, 2.0, "need 1 break each"),
        ((_finite(0.0, 1.0), _non_finite(1.0, 2.0)), (_jump(1.5),), 0.5, 2.0, "need 1 break each"),
        ((_finite(0.0, 0.5), _finite(1.5, 2.0)), (_jump(1.75),), 0.5, 2.0, "between its 2 finite pieces"),
        ((_finite(0.0, 0.25), _finite(1.75, 2.0)), (_jump(1.5),), 0.5, 2.0, "too far from a finite piece"),
    ],
)
def test_description_refuses_a_broken_guarantee(pieces, breaks, x_resolution, b, match):
    """A description that breaks a guarantee of its class docstring raises `ValidationError`."""
    # --- act / assert -----------------
    with pytest.raises(ValidationError, match=match):
        _description(pieces=pieces, breaks=breaks, x_resolution=x_resolution, b=b)


@pytest.mark.parametrize(
    "x, y, match",
    [
        ((), (), "at least 1 point"),
        ((0.0, 1.0), (1.0,), "1 value of f per x-value"),
        ((1.0, 0.0), (1.0, 1.0), "must ascend"),
        ((0.0, 1.0), (1.0, float("nan")), "finite number"),
    ],
)
def test_finite_piece_refuses_broken_points(x, y, match):
    """A finite piece that breaks 1 of its rules raises `ValidationError`."""
    # --- act / assert -----------------
    with pytest.raises(ValidationError, match=match):
        FiniteFunctionCurvePiece(x=x, y=y)


def test_non_finite_piece_refuses_reversed_ends():
    """A non-finite piece whose ends are reversed raises `ValidationError`."""
    # --- act / assert -----------------
    with pytest.raises(ValidationError, match="x_start < x_end"):
        _non_finite(1.0, 0.5)
