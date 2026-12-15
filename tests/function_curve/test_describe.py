"""`describe_function_curve` describes a curve in pieces that cover the described x-range, the same on every call."""

import json
import math

import numpy as np
import pytest

from sunnbear._core.benchmark.protocol import compute_c_of_mc_tuple
from sunnbear._core.function_curve import (
    FiniteFunctionCurvePiece,
    FunctionCurveDescription,
    NonFiniteFunctionCurvePiece,
    describe_function_curve,
)
from sunnbear._core.problems.core import CRange, FormulaRegistry


@pytest.fixture
def cubic():
    """Return the example cubic ``x^3 - 0.2*x - c`` on ``[-2, 2]``."""
    return FormulaRegistry.candidate_from_id("f99.801[p1=0.2]").calibrated(CRange(c_min=-1.0, c_max=1.0))


class _ProblemWithNonFiniteStretches:
    """A `_ProblemWithNonFiniteStretches` stands in for a test problem on ``[-1, 1]``.

    Its f is finite only where `is_finite_at` returns True.
    """

    a, b = -1.0, 1.0

    def __init__(self, is_finite_at):
        self.is_finite_at = is_finite_at

    def build_x_fun(self, c: float):
        """Return f at `c`: ``x + c`` where `is_finite_at` returns True; elsewhere f returns NaN for x < 0 and raises
        `ZeroDivisionError` for x >= 0."""

        def f(x: float) -> float:
            if self.is_finite_at(x):
                return x + c
            elif x < 0.0:
                return math.nan
            else:
                raise ZeroDivisionError

        return f


@pytest.mark.parametrize(
    "x_start, x_end, expected_x_range",
    [(None, None, (-2.0, 2.0)), (-3.0, 3.0, (-3.0, 3.0)), (0.0, None, (0.0, 2.0))],
)
def test_describe_gives_1_finite_piece_over_the_described_x_range(cubic, x_start, x_end, expected_x_range):
    """A curve with finite values everywhere is 1 finite piece over the described x-range, by default the interval,
    its points at most x_resolution apart as a fraction of the interval's width."""
    # --- act --------------------------
    description = describe_function_curve(cubic, c=0.5, x_start=x_start, x_end=x_end, x_resolution=0.001)

    # --- assert -----------------------
    (piece,) = description.pieces
    assert isinstance(piece, FiniteFunctionCurvePiece)
    assert (description.x_start, description.x_end) == expected_x_range
    assert (piece.x_start, piece.x_end) == expected_x_range
    assert np.max(np.diff(piece.x)) <= 0.001 * 4.0 * (1.0 + 1e-9)
    assert piece.y == tuple(cubic.build_x_fun(0.5)(x) for x in piece.x)
    assert (description.a, description.b, description.c, description.breaks) == (-2.0, 2.0, 0.5, ())


@pytest.mark.parametrize("narrowing_factor", [1e6, 1e9])
def test_describe_accepts_a_narrow_described_x_range(cubic, narrowing_factor):
    """A described x-range about `narrowing_factor` times narrower than the interval gives 1 finite piece, although the
    rounding of its x-values makes some steps longer than the largest distance that `x_resolution` allows."""
    # --- arrange ----------------------
    x_start = 0.37
    x_end = x_start + 4.0 / narrowing_factor
    # `x_resolution` is a fraction of the width of the interval [-2, 2], which is 4, so this value makes the grid 1000
    # steps, each as long as `x_resolution` allows.
    x_resolution = (x_end - x_start) / 4.0 / 1000

    # --- act --------------------------
    description = describe_function_curve(cubic, c=0.5, x_start=x_start, x_end=x_end, x_resolution=x_resolution)

    # --- assert -----------------------
    (piece,) = description.pieces
    assert (piece.x_start, piece.x_end) == (x_start, x_end)


def test_describe_gives_the_same_result_on_every_call(cubic):
    """Repeated calls with the same arguments return equal descriptions."""
    # --- act / assert -----------------
    assert describe_function_curve(cubic, c=0.7, x_resolution=0.01) == describe_function_curve(
        cubic, c=0.7, x_resolution=0.01
    )


@pytest.mark.parametrize(
    "is_finite_at, x_resolution, x_start, x_end, expected_pieces",
    [
        (
            lambda x: -0.5 <= x <= 0.0,
            0.125,
            None,
            None,
            (
                NonFiniteFunctionCurvePiece(x_start=-1.0, x_end=-0.5),
                FiniteFunctionCurvePiece(x=(-0.5, -0.25, 0.0), y=(-0.5, -0.25, 0.0)),
                NonFiniteFunctionCurvePiece(x_start=0.0, x_end=1.0),
            ),
        ),
        (lambda x: False, 0.5, None, None, (NonFiniteFunctionCurvePiece(x_start=-1.0, x_end=1.0),)),
        (  # the described x-range reaches outside the interval
            lambda x: -1.0 <= x <= 1.0,
            0.25,
            -2.0,
            2.0,
            (
                NonFiniteFunctionCurvePiece(x_start=-2.0, x_end=-1.0),
                FiniteFunctionCurvePiece(x=(-1.0, -0.5, 0.0, 0.5, 1.0), y=(-1.0, -0.5, 0.0, 0.5, 1.0)),
                NonFiniteFunctionCurvePiece(x_start=1.0, x_end=2.0),
            ),
        ),
    ],
)
def test_describe_makes_each_stretch_without_finite_values_a_non_finite_piece(
    is_finite_at, x_resolution, x_start, x_end, expected_pieces
):
    """A run of x-values where f raises or is not finite becomes a non-finite piece, which ends at a finite point,
    or at an end of the described x-range."""
    # --- arrange ----------------------
    problem = _ProblemWithNonFiniteStretches(is_finite_at=is_finite_at)

    # --- act --------------------------
    description = describe_function_curve(
        problem,  # ty: ignore[invalid-argument-type]
        c=0.0,
        x_start=x_start,
        x_end=x_end,
        x_resolution=x_resolution,
    )

    # --- assert -----------------------
    assert description.pieces == expected_pieces


def test_description_writes_each_piece_s_kind_to_json_and_reads_it_back():
    """The JSON of a description names each piece's kind, and reading it back gives the same description."""
    # --- arrange ----------------------
    problem = _ProblemWithNonFiniteStretches(is_finite_at=lambda x: x >= 0.0)
    description = describe_function_curve(problem, c=0.0, x_resolution=0.5)  # ty: ignore[invalid-argument-type]

    # --- act --------------------------
    json_text = description.model_dump_json()

    # --- assert -----------------------
    assert [piece["kind"] for piece in json.loads(json_text)["pieces"]] == ["non_finite", "finite"]
    assert FunctionCurveDescription.model_validate_json(json_text) == description


def test_describe_finds_the_root_of_the_cubic(cubic):
    """The cubic at c = 0.5 has 1 found root, and f changes sign between 1 grid step below and 1 grid step above it."""
    # --- arrange ----------------------
    f = cubic.build_x_fun(0.5)

    # --- act --------------------------
    description = describe_function_curve(cubic, c=0.5, x_resolution=0.001)

    # --- assert -----------------------
    step = 0.001 * (description.b - description.a)  # the largest distance between 2 consecutive points
    (root_x,) = description.roots
    assert f(root_x - step) < 0.0 < f(root_x + step)


def test_description_writes_its_roots_to_json_and_reads_them_back(cubic):
    """The JSON of a description holds its roots, and reading it back computes the same roots again."""
    # --- arrange ----------------------
    description = describe_function_curve(cubic, c=0.5, x_resolution=0.01)

    # --- act --------------------------
    json_text = description.model_dump_json()

    # --- assert -----------------------
    assert tuple(json.loads(json_text)["roots"]) == description.roots
    assert FunctionCurveDescription.model_validate_json(json_text) == description


@pytest.mark.parametrize("x_resolution", [0.0, -0.1, 1.5])
def test_describe_refuses_an_x_resolution_outside_its_range(cubic, x_resolution):
    """An `x_resolution` outside (0, 1] raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="x_resolution"):
        describe_function_curve(cubic, c=0.0, x_resolution=x_resolution)


def test_describe_at_an_mc_tuple_index_uses_the_c_of_that_tuple(cubic):
    """Given `mc_tuple_index`, the curve is described at the c of that tuple, and the result's `c` equals that c."""
    # --- arrange ----------------------
    c = compute_c_of_mc_tuple(cubic, mc_tuple_index=517)

    # --- act --------------------------
    description = describe_function_curve(cubic, mc_tuple_index=517, x_resolution=0.01)

    # --- assert -----------------------
    assert description == describe_function_curve(cubic, c=c, x_resolution=0.01)
    assert description.c == c


@pytest.mark.parametrize("c, mc_tuple_index", [(None, None), (0.0, 0)])
def test_describe_refuses_both_or_neither_of_c_and_mc_tuple_index(cubic, c, mc_tuple_index):
    """Giving both or neither of `c` and `mc_tuple_index` raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="exactly 1 of c and mc_tuple_index"):
        describe_function_curve(cubic, c=c, mc_tuple_index=mc_tuple_index, x_resolution=0.01)


@pytest.mark.parametrize("x_start, x_end", [(1.0, 1.0), (1.0, -1.0), (-math.inf, 1.0), (0.0, math.nan)])
def test_describe_refuses_a_described_x_range_that_is_not_finite_or_does_not_ascend(cubic, x_start, x_end):
    """Ends of the described x-range that are not finite, or that do not ascend, raise `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="x_start < x_end"):
        describe_function_curve(cubic, c=0.0, x_start=x_start, x_end=x_end, x_resolution=0.01)
