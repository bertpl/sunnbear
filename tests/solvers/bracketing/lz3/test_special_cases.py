"""These tests assert how `LZ3` handles a root at an x-value that it evaluates, and function values whose squares
float64 cannot represent."""

import pytest

from sunnbear.solvers import LZ3, SolveStatus
from tests.solvers.example_functions import cubic


@pytest.mark.parametrize(
    "f", [lambda x: x - 0.5, lambda x: 0.5 - x]
)  # The 2 functions cover both interval orientations.
def test_a_root_at_the_midpoint_ends_the_solve_after_3_evaluations(f):
    """A root at the midpoint of the initial interval ends the solve at the first x-value after the 2 bounds."""
    # --- act --------------------------
    result = LZ3().solve(f, 0.0, 1.0, xtol=1e-10, max_fevals=10)

    # --- assert -----------------------
    assert (result.x, result.status, result.n_fevals) == (0.5, SolveStatus.CONVERGED, 3)


@pytest.mark.parametrize("exponent", [-600, -40, 40, 600])
def test_scaling_f_by_a_power_of_2_changes_no_step(exponent):
    """`LZ3` evaluates the same x-values on `cubic` and on `cubic` times a power of 2, also where the squares of the
    function values overflow or underflow."""
    # --- arrange ----------------------
    expected = LZ3().solve(cubic, 1.0, 2.0, xtol=1e-10, max_fevals=60, history_enabled=True)

    # --- act --------------------------
    result = LZ3().solve(lambda x: 2.0**exponent * cubic(x), 1.0, 2.0, xtol=1e-10, max_fevals=60, history_enabled=True)

    # --- assert -----------------------
    assert result.status is SolveStatus.CONVERGED
    assert result.evaluated_x_values == expected.evaluated_x_values


def test_a_product_that_overflows_leads_to_bisection():
    """Where the products in the formulas for the roots of the 2 lines overflow, the first step after the midpoint of
    ``[0, 1000]`` evaluates the midpoint of the remaining interval, and the solve still converges."""
    # --- act --------------------------
    result = LZ3().solve(lambda x: 1e305 * (x - 130.0), 0.0, 1000.0, xtol=1e-6, max_fevals=200, history_enabled=True)

    # --- assert -----------------------
    assert result.evaluated_x_values[3] == 250.0
    assert result.status is SolveStatus.CONVERGED
    assert abs(result.x - 130.0) <= 1e-6
