"""These tests assert how `LZ4` handles a root at an x-value that it evaluates, and how it handles function values and
slopes whose products, such as squares and cubes, float64 cannot represent."""

import pytest

from sunnbear.solvers import LZ4, SolveStatus
from tests.solvers.example_functions import CUBIC_ROOT, cubic


@pytest.mark.parametrize(
    "f", [lambda x: x - 0.5, lambda x: 0.5 - x]
)  # The 2 functions cover both interval orientations.
def test_a_root_at_the_midpoint_ends_the_solve_after_3_evaluations(f):
    """A root at the midpoint of the initial interval ends the solve at the first x-value after the 2 bounds."""
    # --- act --------------------------
    result = LZ4().solve(f, 0.0, 1.0, xtol=1e-10, max_fevals=10)

    # --- assert -----------------------
    assert (result.x, result.status, result.n_fevals) == (0.5, SolveStatus.CONVERGED, 3)


@pytest.mark.parametrize("scale", [1e200, 1e120, 1e-120, 1e-200])
def test_a_function_whose_squares_or_cubes_overflow_or_underflow_converges(scale):
    """Where the squares or cubes of the function values and slopes overflow or underflow, `LZ4` takes Newton or
    bisection steps in place of the third-order step, and still converges."""
    # --- act --------------------------
    result = LZ4().solve(lambda x: scale * cubic(x), 1.0, 2.0, xtol=1e-10, max_fevals=60)

    # --- assert -----------------------
    assert result.status is SolveStatus.CONVERGED
    assert abs(result.x - CUBIC_ROOT) <= 1e-10


@pytest.mark.parametrize("sign", [1.0, -1.0])  # The 2 signs cover both interval orientations.
def test_slopes_whose_product_underflows_cost_no_extra_evaluations(sign):
    """On a cubic scaled by 2^-600, the product of 2 slopes of `LZ4`'s interpolating parabola underflows to 0, and `LZ4`
    still needs no more evaluations than on the cubic itself."""
    # --- act --------------------------
    results = [
        LZ4().solve(lambda x, scale=scale: sign * scale * cubic(x), 1.0, 2.0, xtol=1e-10, max_fevals=60)
        for scale in (1.0, 2.0**-600)
    ]

    # --- assert -----------------------
    assert all(result.status is SolveStatus.CONVERGED for result in results)
    assert results[1].n_fevals <= results[0].n_fevals
