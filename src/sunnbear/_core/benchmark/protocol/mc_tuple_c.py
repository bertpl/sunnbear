"""This module computes a benchmark run's ``c`` for the tuples of the shipped Monte Carlo tuple set.

`compute_c_values_of_mc_tuples` returns the ``c`` of every tuple, and `compute_c_of_mc_tuple` the ``c`` of 1 tuple.

The shipped tuple set comes in the sizes of `MCTuplesSize`, and the tuples of each size are the first tuples of the
next size, so an index names the same tuple at every size. Both functions count the tuples from 0, in the order of the
tuples of the largest size.

Each returned value is the exact value of ``c`` with which a benchmark run evaluates f in its solve for the tuple,
because the tuple's ``v``, its value between 0 and 1 that sets its ``c``, is mapped onto the test problem's c-range
with `MCSolveSettings.map_v_onto_c_range`, as the run maps it.
"""

import numpy as np

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.problems.core import TestProblem

from .mc_solve_settings import MCSolveSettings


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
