"""These tests assert how `LZ2` handles a root at an x-value that it evaluates."""

import pytest

from sunnbear.solvers import LZ2, SolveStatus


@pytest.mark.parametrize(
    "f", [lambda x: x - 0.5, lambda x: 0.5 - x]
)  # The 2 functions cover both interval orientations.
def test_a_root_at_the_midpoint_ends_the_solve_after_3_evaluations(f):
    """A root at the midpoint of the initial interval ends the solve at the first x-value after the 2 bounds."""
    # --- act --------------------------
    result = LZ2().solve(f, 0.0, 1.0, xtol=1e-10, max_fevals=10)

    # --- assert -----------------------
    assert (result.x, result.status, result.n_fevals) == (0.5, SolveStatus.CONVERGED, 3)
