"""This module computes a benchmark run's ``c`` and `xtol` for the tuples of the shipped Monte Carlo tuple set.

- `compute_c_values_of_mc_tuples` returns the ``c`` of every tuple, and `compute_c_of_mc_tuple` the ``c`` of 1 tuple;
- `compute_xtols_of_mc_tuples` returns the `xtol` of every tuple.

The shipped tuple set comes in the sizes of `MCTuplesSize`, and the tuples of each size are the first tuples of the
next size, so an index names the same tuple at every size. Both functions count the tuples from 0, in the order of the
tuples of the largest size.

Each returned value is the exact value with which a benchmark run solves for the tuple, because `MCSolveSettings`
computes it, as it does for the run: the tuple's ``v`` sets its ``c`` within the test problem's c-range, and its ``u``
sets its `xtol` within the range from `compute_xtol_range`.
"""

import numpy as np

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.problems.core import TestProblem

from .mc_solve_settings import MCSolveSettings
from .tolerances import DEFAULT_N_BISECTION_FEVALS


# ==================================================================================================
#  compute_c_values_of_mc_tuples
# ==================================================================================================
def compute_c_values_of_mc_tuples(problem: TestProblem) -> np.ndarray:
    """Return a benchmark run's ``c`` for each tuple of the shipped tuple set.

    The result holds 1 value per tuple of the largest size in `MCTuplesSize`, in the order of those tuples, each within
    `problem`'s c-range.
    """
    return MCSolveSettings.map_v_onto_c_range(load_mc_tuples(max(MCTuplesSize)).v, problem.c_range)


# ==================================================================================================
#  compute_c_of_mc_tuple
# ==================================================================================================
def compute_c_of_mc_tuple(problem: TestProblem, *, mc_tuple_index: int) -> float:
    """Return a benchmark run's ``c`` for the tuple at `mc_tuple_index` of the shipped tuple set.

    Args:
        problem: The test problem, onto whose c-range the tuple's ``v`` is mapped.
        mc_tuple_index: The index of the tuple, counted from 0 in the order of the tuples of the largest size; below the
            largest size. An index names the same tuple at every size.

    Raises:
        ValueError: If `mc_tuple_index` is negative or not below the largest size; a negative index does not count
            from the end.
    """
    largest_size = max(MCTuplesSize)
    if not 0 <= mc_tuple_index < largest_size:
        raise ValueError(f"mc_tuple_index must lie in [0, {largest_size - 1}] (got {mc_tuple_index}).")
    else:
        return float(compute_c_values_of_mc_tuples(problem)[mc_tuple_index])


# ==================================================================================================
#  compute_xtols_of_mc_tuples
# ==================================================================================================
def compute_xtols_of_mc_tuples(problem: TestProblem) -> np.ndarray:
    """Return a benchmark run's `xtol` at the default `n_bisection_fevals` for each tuple of the shipped tuple set.

    The result holds 1 value per tuple of the largest size in `MCTuplesSize`, in the order of those tuples, each within
    the range that `compute_xtol_range` gives for `problem`'s interval and `DEFAULT_N_BISECTION_FEVALS`.
    """
    mc_solve_settings = MCSolveSettings.from_test_problem(
        problem, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS, mc_tuples=load_mc_tuples(max(MCTuplesSize))
    )
    return mc_solve_settings.xtols
