"""`describe_function_curve` describes a curve in pieces that cover the interval, the same on every call."""

import json
import math

import numpy as np
import pytest

from sunnbear._core.problems.core import CRange, FormulaRegistry
from sunnbear._core.problems.function_curve import (
    FiniteFunctionCurvePiece,
    FunctionCurveDescription,
    NonFiniteFunctionCurvePiece,
    describe_function_curve,
)


@pytest.fixture
def cubic():
    """Return the example cubic ``x^3 - 0.2*x - c`` on ``[-2, 2]``."""
    return FormulaRegistry.candidate_from_id("f99.801[p1=0.2]").calibrated(CRange(c_min=-1.0, c_max=1.0))


class _ProblemWithoutFiniteValues:
    """A stand-in for a test problem on ``[-1, 1]`` whose f has no finite value where `is_finite_at` says so."""

    a, b = -1.0, 1.0

    def __init__(self, is_finite_at):
        self.is_finite_at = is_finite_at

    def build_x_fun(self, c: float):
        """Return f at `c`: ``x + c`` where `is_finite_at`, NaN or an exception elsewhere."""

        def f(x: float) -> float:
            if self.is_finite_at(x):
                return x + c
            elif x < 0.0:
                return math.nan
            else:
                raise ZeroDivisionError

        return f


def test_describe_gives_1_finite_piece_over_the_interval(cubic):
    """A curve with finite values everywhere is 1 finite piece from a to b, its points at most x_resolution apart."""
    # --- act --------------------------
    description = describe_function_curve(cubic, c=0.5, x_resolution=0.001)

    # --- assert -----------------------
    (piece,) = description.pieces
    assert isinstance(piece, FiniteFunctionCurvePiece)
    assert (piece.x_start, piece.x_end) == (-2.0, 2.0)
    assert np.max(np.diff(piece.x)) <= 0.001 * 4.0 * (1.0 + 1e-9)
    assert piece.y == tuple(cubic.build_x_fun(0.5)(x) for x in piece.x)
    assert (description.c, description.breaks) == (0.5, ())


def test_describe_gives_the_same_result_on_every_call(cubic):
    """Repeated calls with the same arguments return equal descriptions."""
    # --- act / assert -----------------
    assert describe_function_curve(cubic, c=0.7, x_resolution=0.01) == describe_function_curve(
        cubic, c=0.7, x_resolution=0.01
    )


def test_describe_makes_each_stretch_without_finite_values_a_non_finite_piece():
    """Each run of values that raise or are not finite becomes a non-finite piece between its finite neighbors."""
    # --- arrange ----------------------
    problem = _ProblemWithoutFiniteValues(is_finite_at=lambda x: -0.5 <= x <= 0.0)

    # --- act --------------------------
    description = describe_function_curve(problem, c=0.0, x_resolution=0.125)  # ty: ignore[invalid-argument-type]

    # --- assert -----------------------
    assert description.pieces == (
        NonFiniteFunctionCurvePiece(x_start=-1.0, x_end=-0.5),
        FiniteFunctionCurvePiece(x=(-0.5, -0.25, 0.0), y=(-0.5, -0.25, 0.0)),
        NonFiniteFunctionCurvePiece(x_start=0.0, x_end=1.0),
    )


def test_describe_gives_1_non_finite_piece_for_a_curve_without_finite_values():
    """A curve without any finite value is 1 non-finite piece from a to b."""
    # --- arrange ----------------------
    problem = _ProblemWithoutFiniteValues(is_finite_at=lambda x: False)

    # --- act --------------------------
    description = describe_function_curve(problem, c=0.0, x_resolution=0.5)  # ty: ignore[invalid-argument-type]

    # --- assert -----------------------
    assert description.pieces == (NonFiniteFunctionCurvePiece(x_start=-1.0, x_end=1.0),)


def test_describe_writes_each_piece_s_kind_to_json_and_reads_it_back():
    """The JSON of a description names each piece's kind, and reading it back gives the same description."""
    # --- arrange ----------------------
    problem = _ProblemWithoutFiniteValues(is_finite_at=lambda x: x >= 0.0)
    description = describe_function_curve(problem, c=0.0, x_resolution=0.5)  # ty: ignore[invalid-argument-type]

    # --- act --------------------------
    json_text = description.model_dump_json()

    # --- assert -----------------------
    assert [piece["kind"] for piece in json.loads(json_text)["pieces"]] == ["non_finite", "finite"]
    assert FunctionCurveDescription.model_validate_json(json_text) == description


@pytest.mark.parametrize("x_resolution", [0.0, -0.1, 1.5])
def test_describe_refuses_an_x_resolution_outside_its_range(cubic, x_resolution):
    """An `x_resolution` outside (0, 1] raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="x_resolution"):
        describe_function_curve(cubic, c=0.0, x_resolution=x_resolution)
