"""`compute_c_of_mc_tuple` returns the c of 1 tuple of the shipped tuple set, as a benchmark run maps it."""

import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.protocol import MCSolveSettings, compute_c_of_mc_tuple
from sunnbear._core.problems.core import CRange


@pytest.mark.parametrize("mc_tuple_index", [0, 1, 517, 1023])
def test_the_c_of_a_tuple_is_the_c_of_its_solve_in_a_benchmark_run(mc_tuple_index):
    """The c at an index is exactly the c that `MCSolveSettings` gives the solve of that tuple."""
    # --- arrange ----------------------
    c_range = CRange(c_min=-0.3, c_max=1.7)
    mc_solve_settings = MCSolveSettings(
        a=-1.0, b=2.0, n_bisection_fevals=40, c_range=c_range, mc_tuples=load_mc_tuples(max(MCTuplesSize))
    )

    # --- act --------------------------
    c = compute_c_of_mc_tuple(c_range=c_range, mc_tuple_index=mc_tuple_index)

    # --- assert -----------------------
    assert c == mc_solve_settings.cs[mc_tuple_index]


@pytest.mark.parametrize("mc_tuple_index", [-1, 1024])
def test_an_index_outside_the_largest_size_raises(mc_tuple_index):
    """An index below 0 or at the largest size raises `ValueError`; -1 does not count from the end."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="mc_tuple_index"):
        compute_c_of_mc_tuple(c_range=CRange(c_min=-1.0, c_max=1.0), mc_tuple_index=mc_tuple_index)
