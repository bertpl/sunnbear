"""`MCTuplesSizeResult` gives the size's final base tuples and tuples from its last solve result."""

import numpy as np

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, MCTuplesSizeResult, MCTuplesSolveResult
from sunnbear._core.benchmark.mc_tuples.construction.rotations import tuple_array_of


def test_the_size_s_final_base_tuples_and_tuples_are_those_of_its_last_solve():
    """Of 2 solve results, the second gives the size's `base_tuple_array` and `tuples`."""
    # --- arrange ----------------------
    first, last = np.array([[0.1, 0.3]]), np.array([[0.11, 0.31]])
    solve_results = tuple(
        MCTuplesSolveResult(name=name, base_tuple_array=base_tuple_array, solution=None)
        for name, base_tuple_array in (("cell selection", first), ("refinement", last))
    )

    # --- act --------------------------
    result = MCTuplesSizeResult(size=MCTuplesSize.SIZE_4, t_wall_sec=1.0, solve_results=solve_results)

    # --- assert -----------------------
    assert np.array_equal(result.base_tuple_array, last)
    assert np.array_equal(result.tuples.tuple_array, tuple_array_of(last))
