"""`FunctionCurveDescription` and its pieces refuse to be built when they break a guarantee."""

import pytest
from pydantic import ValidationError

from sunnbear._core.function_curve import (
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


def _finite_with_y(*y: float) -> FiniteFunctionCurvePiece:
    """Return a finite piece on ``[0, 2]`` with evenly spaced x-values and the values `y` of f."""
    n_intervals = len(y) - 1
    return FiniteFunctionCurvePiece(x=tuple(2.0 * idx / n_intervals for idx in range(len(y))), y=y)


def _description(
    pieces, breaks=(), x_resolution: float = 0.5, b: float = 2.0, x_start: float = 0.0, x_end: float | None = None
) -> FunctionCurveDescription:
    """Return a description of the interval ``[0, b]`` at ``c = 0``, by default over that interval; with b = 2,
    `x_resolution` 0.5 allows steps of up to 1."""
    return FunctionCurveDescription(
        a=0.0,
        b=b,
        c=0.0,
        x_start=x_start,
        x_end=b if x_end is None else x_end,
        x_resolution=x_resolution,
        pieces=pieces,
        breaks=breaks,
    )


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
        ((_finite(0.5, 1.5, 2.0),), (), 0.5, 2.0, "cover the described x-range"),
        ((_finite(0.0, 1.0, 1.5),), (), 0.5, 2.0, "cover the described x-range"),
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


@pytest.mark.parametrize(
    "pieces, expected_root_xs",
    [
        ((_finite_with_y(-1.0, 3.0, 3.0),), (0.25,)),  # where the line between 2 consecutive points crosses 0
        ((_finite_with_y(-1.0, 0.0, 1.0),), (1.0,)),  # an exact 0 between values of opposite signs
        ((_finite_with_y(1.0, 0.0, 1.0),), ()),  # an exact 0 between values of the same sign
        ((_finite_with_y(-1.0, 0.0, 0.0, 1.0, 1.0),), (0.75,)),  # the middle of a run of exact zeros
        ((_finite_with_y(0.0, 1.0, 1.0),), (0.0,)),  # an exact 0 at a
        ((_finite_with_y(1.0, 1.0, 0.0),), (2.0,)),  # an exact 0 at b
        ((_finite_with_y(1.0, 2.0, 3.0),), ()),
        ((_finite_with_y(-1.0, 1.0, -1.0, 1.0, -1.0),), (0.25, 0.75, 1.25, 1.75)),
        ((_finite_with_y(-1e308, 1e308, 1e308),), (0.5,)),  # the difference of the 2 values overflows
        (
            (_finite_with_y(-1e-320, 1e-320, 1e-320),),
            (0.5,),
        ),  # a sign test by the product of the 2 values would underflow to 0
        (  # f has no value on a non-finite piece, so a sign change across it is no root
            (
                FiniteFunctionCurvePiece(x=(0.0, 0.5), y=(-1.0, -1.0)),
                _non_finite(0.5, 1.5),
                FiniteFunctionCurvePiece(x=(1.5, 2.0), y=(1.0, 1.0)),
            ),
            (),
        ),
    ],
)
def test_roots_are_the_sign_changes_within_a_finite_piece(pieces, expected_root_xs):
    """Each case's roots follow the rules of `FunctionCurveDescription.roots`."""
    # --- act --------------------------
    description = _description(pieces=pieces)

    # --- assert -----------------------
    assert description.roots == expected_root_xs


def test_description_refuses_input_that_is_not_a_mapping():
    """Input that is not a mapping of fields, such as a JSON list, raises `ValidationError`."""
    # --- act / assert -----------------
    with pytest.raises(ValidationError, match="valid dictionary"):
        FunctionCurveDescription.model_validate([1.0, 2.0])


@pytest.mark.parametrize("x_start, x_end", [(1.0, 1.0), (1.5, 0.5)])
def test_description_refuses_a_described_x_range_whose_ends_do_not_ascend(x_start, x_end):
    """A described x-range with ``x_start >= x_end`` raises `ValidationError`, as it does when read back from JSON."""
    # --- act / assert -----------------
    with pytest.raises(ValidationError, match="x_start < x_end"):
        _description(pieces=(_finite(x_start),), x_start=x_start, x_end=x_end)


def test_description_covers_a_described_x_range_wider_than_the_interval():
    """Pieces that cover a described x-range around the interval build a description; an exact 0 of f at a, inside
    that range, is a root only where f changes sign."""
    # --- act --------------------------
    description = _description(
        pieces=(_non_finite(-1.0, 0.0), FiniteFunctionCurvePiece(x=(0.0, 1.0, 2.0, 3.0), y=(0.0, 1.0, 1.0, 1.0))),
        x_start=-1.0,
        x_end=3.0,
    )

    # --- assert -----------------------
    assert (description.a, description.b, description.x_start, description.x_end) == (0.0, 2.0, -1.0, 3.0)
    assert description.roots == ()
