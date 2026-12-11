"""`compute_c_of_mc_tuple` returns the ``c`` that a benchmark run uses for 1 tuple of the shipped MC tuple set."""

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.problems.core import CRange

from .mc_solve_settings import MCSolveSettings


# ==================================================================================================
#  compute_c_of_mc_tuple
# ==================================================================================================
def compute_c_of_mc_tuple(*, c_range: CRange, mc_tuple_index: int) -> float:
    """Return the ``c`` that a benchmark run uses for the tuple at `mc_tuple_index` of the shipped tuple set.

    `mc_tuple_index` counts from 0 in the order of the largest size of the shipped tuple set. Each size is a prefix of
    the next, so the index names the same tuple at every size.

    The ``v`` of every tuple of the largest size is mapped onto `c_range` with `MCSolveSettings.map_v_onto_c_range`, as
    a benchmark run maps them, so the result is the exact float at which the run's solve of that tuple evaluates f.

    Args:
        c_range: The c-range of the test problem.
        mc_tuple_index: The index of the tuple; at least 0 and below the largest size.

    Raises:
        ValueError: If `mc_tuple_index` lies outside that range; a negative index does not count from the end.
    """
    largest_size = max(MCTuplesSize)
    if not 0 <= mc_tuple_index < largest_size:
        raise ValueError(f"mc_tuple_index must lie in [0, {largest_size - 1}] (got {mc_tuple_index}).")
    else:
        cs = MCSolveSettings.map_v_onto_c_range(load_mc_tuples(largest_size).v, c_range)
        return float(cs[mc_tuple_index])
