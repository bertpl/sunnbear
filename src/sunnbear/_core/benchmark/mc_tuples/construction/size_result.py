"""`MCTuplesSizeResult` records how 1 size of the tuple-set construction was built: the results of its solves."""

from dataclasses import dataclass

import numpy as np

from sunnbear._core.benchmark.mc_tuples.core import MCTuples, MCTuplesSize

from .solve import MCTuplesSolveResult


# ==================================================================================================
#  MCTuplesSizeResult
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MCTuplesSizeResult:
    """`MCTuplesSizeResult` describes 1 finished size of a construction, for progress reports and inspection.

    Attributes:
        size: The size built, in tuples.
        t_wall_sec: The size's wall-clock time: its populations and its solves, with max-div's start-up and shut-down
            time.
        solve_results: The result of each of the size's solves, in the order in which they ran; the last holds the
            size's final tuples.
    """

    size: MCTuplesSize
    t_wall_sec: float
    solve_results: tuple[MCTuplesSolveResult, ...]

    @property
    def base_tuple_array(self) -> np.ndarray:
        """Return the size's final base tuples, as a `(size / 4, 2)` array, with the size below's base tuples first."""
        return self.solve_results[-1].base_tuple_array

    @property
    def tuples(self) -> MCTuples:
        """Return the size's final tuples, with the size below's tuples first."""
        tuple_array = self.solve_results[-1].tuple_array
        return MCTuples(tuple_array[:, 0], tuple_array[:, 1])
