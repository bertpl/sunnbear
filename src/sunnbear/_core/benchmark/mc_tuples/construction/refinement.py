"""`MCTuplesRefinementSolve`, a size's second solve, moves each new base tuple within its LHS cell of the largest size.

The cell selection (`cell_selection`) draws only a few candidates per LHS cell of the largest size, so each new base
tuple that it picks can still move to a better position within that cell.

The refinement draws a population only in the new base tuples' LHS cells of the largest size: each base tuple,
followed by many candidates spread evenly over its cell (`MCTuplesPopulation.draw_in_lhs_cells_of`).

Besides the weighted constraint that keeps the dummy rotational sibling tuple and the size below (`solve`), 1 constraint
per new base tuple's LHS cell of the largest size requires exactly 1 new base tuple in that cell.

Every size's LHS lanes are made of whole LHS lanes of the largest size, and its tiles of whole LHS cells of the largest
size, so a base tuple that moves within its LHS cell of the largest size keeps its LHS lanes and its tile at every size.

max-div starts from the cell selection's base tuples, so the refinement ends with a score at least as high as theirs.
"""

import numpy as np
from max_div import Constraint

from sunnbear._core.benchmark.mc_tuples.core import MCTuplesSize

from .iteration_budgets import MCTuplesIterationBudgets
from .population import MCTuplesPopulation
from .solve import MCTuplesSolve, MCTuplesSolveSettings


# ==================================================================================================
#  MCTuplesRefinementSolve
# ==================================================================================================
class MCTuplesRefinementSolve(MCTuplesSolve):
    """`MCTuplesRefinementSolve` is the max-div solve that moves a size's new base tuples within their LHS cells.

    Their LHS cells are those of the largest size.

    Attributes:
        n_random_candidates_per_cell: The number of candidates that the population draws in each LHS cell of the largest
            size of a new base tuple, besides that base tuple.
    """

    def __init__(
        self,
        *,
        n_random_candidates_per_cell: int,
        cell_selection_base_tuple_array: np.ndarray,
        size: MCTuplesSize,
        settings: MCTuplesSolveSettings,
        iteration_budgets: MCTuplesIterationBudgets,
    ) -> None:
        """Draw the population in the new base tuples' LHS cells of the largest size.

        `cell_selection_base_tuple_array` holds the size's base tuples after the cell selection: the size below's base
        tuples first, then the new base tuples. Drawing the population advances `settings.rng`.
        """
        self.n_random_candidates_per_cell = n_random_candidates_per_cell
        n_required_base_tuples = size.n_required // 4
        n_new_base_tuples = size.n_new // 4
        n_per_cell = n_random_candidates_per_cell + 1
        population = MCTuplesPopulation.draw_in_lhs_cells_of(
            cell_selection_base_tuple_array[n_required_base_tuples:],
            n_random_candidates_per_cell,
            max(MCTuplesSize),
            settings.rng,
        )
        # The population holds each new base tuple's candidates as 1 block, the base tuple first.
        block_starts = 1 + n_required_base_tuples + n_per_cell * np.arange(n_new_base_tuples)
        super().__init__(
            name="refinement",
            population=population,
            required_base_tuple_array=cell_selection_base_tuple_array[:n_required_base_tuples],
            size=size,
            settings=settings,
            new_base_tuple_constraints=[
                Constraint(int_set=set(range(start, start + n_per_cell)), min_count=1, max_count=1)
                for start in block_starts.tolist()
            ],
            initial_new_selection=n_per_cell * np.arange(n_new_base_tuples),
            n_iterations_per_worker=iteration_budgets.n_refinement_iterations_per_worker(size),
        )
