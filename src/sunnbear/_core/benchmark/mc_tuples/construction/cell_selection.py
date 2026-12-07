"""`MCTuplesCellSelectionSolve` picks a size's new base tuples from its population in the size's first max-div solve.

A size holds exactly 1 tuple in each of its LHS lanes and tiles when its base tuples' values fill its lower-half LHS
lanes, 1 value per lane, and its base tuples fill its tiles in [0, 0.5]^2, the lower-half tiles, 1 per tile
(`rotations`).

Each LHS lane of the size below spans 4 LHS lanes of the size, and each of its tiles spans 2 by 2 tiles of the size;
the size below's base tuples fill exactly 1 of these lanes and 1 of these tiles. The lanes and tiles that they leave are
the free lanes and the free tiles.

The size's new base tuples fill them exactly: their u and v values are as many as the free lanes, and the new base
tuples are as many as the free tiles.

The population holds the same number of candidates in every free cell: an LHS cell where 2 different free lanes cross,
inside a free tile (`MCTuplesPopulation.draw_in_free_cells`). A candidate anywhere else could never be picked:

- a lane that the size below uses would hold 2 values;
- a diagonal cell holds u and v in 1 LHS lane, which would put 2 tuples in 1 LHS lane on each axis;
- a tile that the size below uses would hold 2 base tuples.

Besides the weighted constraint that keeps the dummy rotational sibling tuple and the size below (`solve`), the solve's
constraints are:

- 1 per free lane, which allows at most 1 new base tuple whose u or v lies in that lane; the number of selected
  candidates, max-div's `k`, then forces every free lane to be used;
- 1 per free tile, which requires exactly 1 new base tuple in that tile.

max-div starts from a random selection that meets these constraints: the assignment of LHS lanes to tiles
(`_assign_lhs_lanes_to_tiles`) gives each free tile 1 free lane along u and 1 along v, and each tile takes a candidate
in the LHS cell of its 2 lanes (`MCTuplesPopulation.pick_1_in_each_lhs_cell`), which is a free cell.
"""

import numpy as np
from max_div import Constraint

from sunnbear._core.benchmark.mc_tuples.core import MCTuplesSize
from sunnbear._core.utils.grouping import group_indices_by_id

from .iteration_budgets import MCTuplesIterationBudgets
from .population import MCTuplesPopulation
from .solve import MCTuplesSolve, MCTuplesSolveSettings


# ==================================================================================================
#  MCTuplesCellSelectionSolve
# ==================================================================================================
class MCTuplesCellSelectionSolve(MCTuplesSolve):
    """`MCTuplesCellSelectionSolve` is the max-div solve that picks the new base tuples of 1 size from its population.

    Attributes:
        free_lanes: The size's lower-half LHS lanes that hold no value of the size below's base tuples, ascending.
        free_tiles: The size's lower-half tiles that hold no base tuple of the size below, ascending.
    """

    def __init__(
        self,
        *,
        n_candidates_per_free_cell: int | None,
        required_base_tuple_array: np.ndarray,
        size: MCTuplesSize,
        solve_settings: MCTuplesSolveSettings,
        iteration_budgets: MCTuplesIterationBudgets,
    ) -> None:
        """Draw the population in the free cells, then a starting selection; both draws advance `solve_settings.rng`.

        `n_candidates_per_free_cell` is the number of candidates in each free cell, at least 1, or None for
        `default_n_candidates_per_free_cell(size)`.
        """
        required_u, required_v = required_base_tuple_array[:, 0], required_base_tuple_array[:, 1]
        occupied_lanes = size.lhs_lane_indices(required_base_tuple_array.ravel())
        self.free_lanes = np.setdiff1d(np.arange(size.n_lower_half_lhs_lanes), occupied_lanes)
        self.free_tiles = np.setdiff1d(size.lower_half_tile_indices, size.tile_indices(required_u, required_v))
        if n_candidates_per_free_cell is None:
            n_candidates_per_free_cell = self.default_n_candidates_per_free_cell(size)
        population = MCTuplesPopulation.draw_in_free_cells(
            n_candidates_per_free_cell, self.free_lanes, self.free_tiles, size, solve_settings.rng
        )
        u_lanes, v_lanes = self._assign_lhs_lanes_to_tiles(self.free_lanes, self.free_tiles, size, solve_settings.rng)
        initial_new_selection = population.pick_1_in_each_lhs_cell(u_lanes, v_lanes, size, solve_settings.rng)
        super().__init__(
            name="cell selection",
            population=population,
            required_base_tuple_array=required_base_tuple_array,
            size=size,
            solve_settings=solve_settings,
            new_base_tuple_constraints=self._lane_and_tile_constraints(population, size),
            initial_new_selection=initial_new_selection,
            n_iterations_per_worker=iteration_budgets.n_cell_selection_iterations_per_worker(size),
        )

    @staticmethod
    def default_n_candidates_per_free_cell(size: MCTuplesSize) -> int:
        """Return the default number of candidates in each free cell of `size`.

        The largest size gets 1 candidate per free cell, the fewest that let the cell selection pick any free cell.

        A smaller size gets the square of the ratio of the largest size's number of free lanes to its own, so that the
        grid of each size's free lanes holds the same number of candidates.

        At a small size, which cell is best depends on where in the cell the tuple sits, and a dense population lets
        the cell selection choose the cell and the position inside it together.
        """
        return (max(MCTuplesSize).n_free_lower_half_lhs_lanes // size.n_free_lower_half_lhs_lanes) ** 2

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _lane_and_tile_constraints(population: MCTuplesPopulation, size: MCTuplesSize) -> list[Constraint]:
        """Return the constraints of the free lanes, then those of the free tiles, as indices into the population.

        The constraint of a free lane allows at most 1 new base tuple with its u or its v in that lane; the constraint
        of a free tile requires exactly 1 new base tuple in that tile.
        """
        u, v = population.u, population.v
        lanes = size.lhs_lane_indices(np.concatenate([u, v]))
        candidates_of_values = np.tile(np.arange(u.size), 2)
        lane_constraints = [
            Constraint(int_set=set(candidates_of_values[group].tolist()), min_count=0, max_count=1)
            for group in group_indices_by_id(lanes)
        ]
        tile_constraints = [
            Constraint(int_set=set(group.tolist()), min_count=1, max_count=1)
            for group in group_indices_by_id(size.tile_indices(u, v))
        ]
        return lane_constraints + tile_constraints

    @staticmethod
    def _assign_lhs_lanes_to_tiles(
        free_lanes: np.ndarray, free_tiles: np.ndarray, size: MCTuplesSize, rng: np.random.Generator
    ) -> tuple[np.ndarray, np.ndarray]:
        """Return a free lane along u and one along v for each free tile, assigned at random, each free lane to 1 tile.

        The tuple of a tile has its u value in the tile's column and its v value in the tile's row, so the tile's u lane
        comes from the LHS lanes under its tile column, and its v lane from those under its tile row.

        LHS lanes are numbered the same way along u and v, so the lanes under tile column `b` and under tile row `b` are
        1 block of `size / n_tiles_per_axis` LHS lanes.

        Each block holds exactly as many free lanes as the free tiles in its tile column and its tile row need: every
        base tuple of the size below that fills a tile of that tile column or tile row fills 1 lane of the block too.

        Returns:
            The lanes along u and the lanes along v, both in the order of `free_tiles`.
        """
        tile_columns, tile_rows = size.tile_columns_and_rows(free_tiles)
        block_indices = size.tile_columns_of_lhs_lanes(free_lanes)
        u_lanes = np.empty(free_tiles.size, dtype=np.int64)
        v_lanes = np.empty(free_tiles.size, dtype=np.int64)
        for block in range(size.n_tiles_per_axis // 2):
            # The block's free lanes go in random order first to the free tiles in tile column `block`, as their u
            # lanes, then to the free tiles in tile row `block`, as their v lanes; the tile on the diagonal, in both,
            # takes 2 distinct lanes of the block.
            lanes = rng.permutation(free_lanes[block_indices == block])
            free_tile_positions_in_block_column = np.flatnonzero(tile_columns == block)
            free_tile_positions_in_block_row = np.flatnonzero(tile_rows == block)
            u_lanes[free_tile_positions_in_block_column] = lanes[: free_tile_positions_in_block_column.size]
            v_lanes[free_tile_positions_in_block_row] = lanes[free_tile_positions_in_block_column.size :]
        return u_lanes, v_lanes
