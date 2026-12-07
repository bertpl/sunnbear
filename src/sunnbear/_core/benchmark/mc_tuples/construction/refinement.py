"""`MCTuplesRefinementSolve` moves each new base tuple of a size within a square around it, inside its LHS cell.

The cell selection (`cell_selection`) picks each new base tuple's LHS cell, but at the larger sizes it holds few
candidates per cell, so each new base tuple can still move to a better position within its cell. Each size runs 2
refinements after the cell selection (`generate`), each on the base tuples of the solve before it:

- refinement 1 searches each new base tuple's whole LHS cell of the size;
- refinement 2 searches a smaller square around the base tuple that refinement 1 picked.

A refinement's population holds each new base tuple, followed by candidates spread evenly over a square around it,
inside its LHS cell of the size (`MCTuplesPopulation.draw_in_squares_around`).

Besides the weighted constraint that keeps the dummy rotational sibling tuple and the size below (`solve`), 1 constraint
per new base tuple requires exactly 1 new base tuple among that base tuple and its candidates.

A base tuple that moves within its LHS cell of the size keeps its LHS lanes and its tile at that size, because a tile
is made of whole LHS cells. It also ends at a position that the cell selection's population could have held, because
the cell selection draws its candidates anywhere in a free cell; the larger sizes are built afterward, in the lanes and
tiles that are then free.

max-div starts from the base tuples of the solve before, which the population holds, so a refinement ends with a score
at least as high as theirs.
"""

import numpy as np
from max_div import Constraint

from sunnbear._core.benchmark.mc_tuples.core import MCTuplesSize

from .iteration_budgets import MCTuplesIterationBudgets
from .population import MCTuplesPopulation
from .solve import MCTuplesSolve, MCTuplesSolveResult, MCTuplesSolveSettings


# ==================================================================================================
#  MCTuplesRefinementSolve
# ==================================================================================================
class MCTuplesRefinementSolve(MCTuplesSolve):
    """`MCTuplesRefinementSolve` is a max-div solve that moves a size's new base tuples within squares around them.

    Attributes:
        n_candidates_per_base_tuple: The number of candidates that the population draws in the square of each new base
            tuple, besides that base tuple.
        square_width_in_lanes: The width of each square, in LHS lanes of the size, at most 1; at 1, a square is the
            base tuple's LHS cell.
    """

    def __init__(
        self,
        *,
        name: str,
        n_candidates_per_base_tuple: int,
        square_width_in_lanes: float,
        previous_solve_result: MCTuplesSolveResult,
        size: MCTuplesSize,
        solve_settings: MCTuplesSolveSettings,
        iteration_budgets: MCTuplesIterationBudgets,
    ) -> None:
        """Draw the population in the squares around the new base tuples of `previous_solve_result`.

        `previous_solve_result` is the result of the size's solve before this one. Drawing the population advances
        `solve_settings.rng`.
        """
        self.n_candidates_per_base_tuple = n_candidates_per_base_tuple
        self.square_width_in_lanes = square_width_in_lanes
        n_required_base_tuples = size.n_required // 4
        population = MCTuplesPopulation.draw_in_squares_around(
            previous_solve_result.base_tuple_array[n_required_base_tuples:],
            n_candidates_per_base_tuple,
            square_width_in_lanes,
            size,
            solve_settings.rng,
        )
        # The population holds each new base tuple's candidates as 1 block, the base tuple first.
        n_candidates_per_block = n_candidates_per_base_tuple + 1
        block_starts = np.arange(0, population.u.size, n_candidates_per_block)
        super().__init__(
            name=name,
            population=population,
            required_base_tuple_array=previous_solve_result.base_tuple_array[:n_required_base_tuples],
            size=size,
            solve_settings=solve_settings,
            new_base_tuple_constraints=[
                Constraint(int_set=set(range(start, start + n_candidates_per_block)), min_count=1, max_count=1)
                for start in block_starts.tolist()
            ],
            initial_new_selection=block_starts,
            n_iterations_per_worker=iteration_budgets.n_refinement_iterations_per_worker(size),
        )
