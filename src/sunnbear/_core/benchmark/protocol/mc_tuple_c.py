"""`compute_c_of_mc_tuple` returns a benchmark run's ``c`` for 1 tuple of the shipped Monte Carlo tuple set."""

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.problems.core import CRange

from .mc_solve_settings import MCSolveSettings


# ==================================================================================================
#  compute_c_of_mc_tuple
# ==================================================================================================
def compute_c_of_mc_tuple(*, c_range: CRange, mc_tuple_index: int) -> float:
    """Return a benchmark run's ``c`` for the tuple at `mc_tuple_index` of the shipped tuple set.

    The shipped tuple set comes in the sizes of `MCTuplesSize`, and the tuples of each size are the first tuples of the
    next size, so an index names the same tuple at every size. `mc_tuple_index` counts from 0 in the order of the
    tuples of the largest size.

    The result is the exact value of ``c`` with which a benchmark run evaluates f in its solve for that tuple, because
    the tuple's ``v``, its value between 0 and 1 that sets its ``c``, is mapped onto `c_range` with
    `MCSolveSettings.map_v_onto_c_range`, as the run maps it.

    Args:
        c_range: The c-range of the test problem, onto which the tuple's ``v`` is mapped.
        mc_tuple_index: The index of the tuple; at least 0 and below the largest size.

    Raises:
        ValueError: If `mc_tuple_index` is negative or not below the largest size; a negative index does not count
            from the end.
    """
    largest_size = max(MCTuplesSize)
    if not 0 <= mc_tuple_index < largest_size:
        raise ValueError(f"mc_tuple_index must lie in [0, {largest_size - 1}] (got {mc_tuple_index}).")
    else:
        cs = MCSolveSettings.map_v_onto_c_range(load_mc_tuples(largest_size).v, c_range)
        return float(cs[mc_tuple_index])
