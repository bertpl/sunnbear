"""`compute_c_values_of_mc_tuples` and `compute_c_of_mc_tuple` return the c of the tuples of the shipped tuple set, and
`compute_xtols_of_mc_tuples` returns their xtol, each as a benchmark run maps the tuples."""

import numpy as np
import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.protocol import (
    DEFAULT_N_BISECTION_FEVALS,
    MCSolveSettings,
    compute_c_of_mc_tuple,
    compute_c_values_of_mc_tuples,
    compute_xtols_of_mc_tuples,
)
from sunnbear._core.problems.core import CRange
from sunnbear._core.problems.core import (
    TestProblem as _TestProblem,  # The underscore alias keeps pytest from collecting the class.
)
from tests.problems.helpers.example_formulas import ExampleCubic

_C_RANGE = CRange(c_min=-0.3, c_max=1.7)


def _test_problem() -> _TestProblem:
    """Return the first candidate of `ExampleCubic`, calibrated to `_C_RANGE`."""
    return ExampleCubic().build_all_candidates()[0].calibrated(_C_RANGE)


def _c_values_of_benchmark_run() -> np.ndarray:
    """Return the c of each tuple of the largest size, as `MCSolveSettings` gives them to a benchmark run's solves."""
    mc_solve_settings = MCSolveSettings(
        a=-1.0, b=2.0, n_bisection_fevals=40, c_range=_C_RANGE, mc_tuples=load_mc_tuples(max(MCTuplesSize))
    )
    return np.asarray(mc_solve_settings.cs)


def test_the_c_values_of_the_tuples_are_the_c_values_of_their_solves_in_a_benchmark_run():
    """The c of every tuple is exactly the c that `MCSolveSettings` gives that tuple, in the same order."""
    # --- act --------------------------
    c_values = compute_c_values_of_mc_tuples(_test_problem())

    # --- assert -----------------------
    assert len(c_values) == max(MCTuplesSize)
    assert np.array_equal(c_values, _c_values_of_benchmark_run())


@pytest.mark.parametrize("mc_tuple_index", [0, 1, 517, 1023])
def test_the_c_of_a_tuple_is_the_c_of_its_solve_in_a_benchmark_run(mc_tuple_index):
    """The c at an index is exactly the c that `MCSolveSettings` gives that tuple."""
    # --- act --------------------------
    c = compute_c_of_mc_tuple(_test_problem(), mc_tuple_index=mc_tuple_index)

    # --- assert -----------------------
    assert c == _c_values_of_benchmark_run()[mc_tuple_index]


@pytest.mark.parametrize("mc_tuple_index", [-1, 1024])
def test_an_index_outside_the_largest_size_raises(mc_tuple_index):
    """An index below 0 or at the largest size raises `ValueError`; -1 does not count from the end."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="mc_tuple_index"):
        compute_c_of_mc_tuple(_test_problem(), mc_tuple_index=mc_tuple_index)


def test_the_xtols_of_the_tuples_are_the_xtols_of_their_solves_in_a_benchmark_run():
    """The xtol of every tuple is exactly the xtol that `MCSolveSettings` gives that tuple in a benchmark run at the
    default `n_bisection_fevals`, in the same order."""
    # --- arrange ----------------------
    problem = _test_problem()
    mc_solve_settings = MCSolveSettings.from_test_problem(
        problem, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS, mc_tuples=load_mc_tuples(max(MCTuplesSize))
    )

    # --- act --------------------------
    xtols = compute_xtols_of_mc_tuples(problem)

    # --- assert -----------------------
    assert len(xtols) == max(MCTuplesSize)
    assert np.array_equal(xtols, mc_solve_settings.xtols)
