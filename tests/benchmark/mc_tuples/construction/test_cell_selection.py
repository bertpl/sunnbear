"""`MCTuplesCellSelectionSolve` draws its population in the free lower-half LHS lanes and tiles, and builds its
constraints and a valid random starting selection."""

import numpy as np
import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize
from sunnbear._core.benchmark.mc_tuples.construction.cell_selection import MCTuplesCellSelectionSolve
from sunnbear._core.benchmark.mc_tuples.construction.iteration_budgets import MCTuplesIterationBudgets
from sunnbear._core.benchmark.mc_tuples.construction.rotations import tuple_array_of
from sunnbear._core.benchmark.mc_tuples.construction.solve import INCLUSION_CONSTRAINT_WEIGHT, MCTuplesSolveSettings

# The smallest size's only base tuple has u in LHS lane 1 of size 16 and v in LHS lane 4, so it lies in tile 1 of size
# 16 (tile column 0, tile row 1). It leaves free the lanes 0, 2, 3, 5, 6 and 7 and the tiles 0, 4 and 5 of [0, 0.5]^2.
_BASE_4 = np.array([[0.1, 0.3]])


def _solve(
    size: MCTuplesSize, required_base_tuple_array: np.ndarray, n_candidates_per_free_cell: int | None
) -> MCTuplesCellSelectionSolve:
    """Return the cell selection of `size` on `required_base_tuple_array`, with `n_candidates_per_free_cell`."""
    return MCTuplesCellSelectionSolve(
        n_candidates_per_free_cell=n_candidates_per_free_cell,
        required_base_tuple_array=required_base_tuple_array,
        size=size,
        solve_settings=MCTuplesSolveSettings(n_workers=1, seed=42, rng=np.random.default_rng(5)),
        iteration_budgets=MCTuplesIterationBudgets(iteration_budget_factor=1.0),
    )


def _base_tuples_up_to(size: MCTuplesSize) -> np.ndarray:
    """Return the base tuples of `size` and every size below it, each size built from its random starting selection
    on a small population, without running max-div."""
    base_tuple_array = np.zeros((0, 2))
    for each_size in MCTuplesSize.up_to(size):
        solve = _solve(each_size, base_tuple_array, n_candidates_per_free_cell=1)
        new = solve.population.base_tuple_array[solve.initial_new_selection]
        base_tuple_array = np.vstack([base_tuple_array, new])
    return base_tuple_array


# ==================================================================================================
#  Free lanes and tiles, population and constraints
# ==================================================================================================
def test_the_population_lies_only_in_the_lanes_and_tiles_that_the_size_below_leaves_free():
    """At size 16, the LHS lanes and the tile of the size below's base tuple are not free, and no candidate lies in
    them."""
    # --- act --------------------------
    solve = _solve(MCTuplesSize.SIZE_16, _BASE_4, n_candidates_per_free_cell=8)

    # --- assert -----------------------
    assert solve.free_lanes.tolist() == [0, 2, 3, 5, 6, 7]
    assert solve.free_tiles.tolist() == [0, 4, 5]
    u, v = solve.population.u, solve.population.v
    for values in (u, v):
        assert np.isin(MCTuplesSize.SIZE_16.lhs_lane_indices(values), solve.free_lanes).all()
    assert np.isin(MCTuplesSize.SIZE_16.tile_indices(u, v), solve.free_tiles).all()


def test_constraints_allow_1_new_value_per_free_lane_require_1_new_base_tuple_per_free_tile_and_keep_the_size_below():
    """Size 16 gets 1 constraint per free lane that allows at most 1 candidate with its u or its v in that lane, 1 per
    free tile that requires exactly 1 candidate in that tile, and the weighted constraint that keeps the dummy
    rotational sibling tuple and the only base tuple of the size below."""
    # --- arrange ----------------------
    solve = _solve(MCTuplesSize.SIZE_16, _BASE_4, n_candidates_per_free_cell=8)
    u, v = solve.population.u, solve.population.v

    # --- act --------------------------
    constraints = solve._constraints()

    # --- assert -----------------------
    lane_constraints, tile_constraints, inclusion = constraints[:6], constraints[6:9], constraints[9]
    assert len(constraints) == 6 + 3 + 1
    assert all(c.min_count == 0 and c.max_count == 1 for c in lane_constraints)
    in_lane_0 = np.flatnonzero(
        (MCTuplesSize.SIZE_16.lhs_lane_indices(u) == 0) | (MCTuplesSize.SIZE_16.lhs_lane_indices(v) == 0)
    )
    assert lane_constraints[0].int_set == set((2 + in_lane_0).tolist())
    assert all(c.min_count == c.max_count == 1 for c in tile_constraints)
    in_tile_0 = np.flatnonzero(MCTuplesSize.SIZE_16.tile_indices(u, v) == 0)
    assert tile_constraints[0].int_set == set((2 + in_tile_0).tolist())
    assert inclusion.int_set == set(range(2))
    assert inclusion.min_count == inclusion.max_count == 2
    assert inclusion.weight == INCLUSION_CONSTRAINT_WEIGHT


# ==================================================================================================
#  Random starting selection
# ==================================================================================================
@pytest.mark.parametrize("size", [MCTuplesSize.SIZE_4, MCTuplesSize.SIZE_16, MCTuplesSize.SIZE_1024])
def test_the_assignment_gives_each_free_tile_a_lane_of_its_tile_column_and_one_of_its_tile_row(size):
    """Every free lane goes to exactly 1 free tile, as its u lane or its v lane, and each tile's u lane lies in its tile
    column and its v lane in its tile row."""
    # --- arrange ----------------------
    if size.size_below is None:
        required_base_tuple_array = np.zeros((0, 2))
    else:
        required_base_tuple_array = _base_tuples_up_to(size.size_below)
    solve = _solve(size, required_base_tuple_array, n_candidates_per_free_cell=1)

    # --- act --------------------------
    u_lanes, v_lanes = solve._assign_lhs_lanes_to_tiles(
        solve.free_lanes, solve.free_tiles, size, np.random.default_rng(9)
    )

    # --- assert -----------------------
    assert np.sort(np.concatenate([u_lanes, v_lanes])).tolist() == solve.free_lanes.tolist()
    lane_centers = (np.concatenate([u_lanes, v_lanes]) + 0.5) / int(size)
    u_centers, v_centers = lane_centers[: u_lanes.size], lane_centers[u_lanes.size :]
    assert size.tile_indices(u_centers, v_centers).tolist() == solve.free_tiles.tolist()


@pytest.mark.parametrize(
    "size, n_candidates_per_free_cell",
    [(MCTuplesSize.SIZE_4, 3), (MCTuplesSize.SIZE_64, 1), (MCTuplesSize.SIZE_1024, 1)],
)
def test_the_random_starting_selection_fills_every_free_lane_and_free_tile_of_the_size(
    size, n_candidates_per_free_cell
):
    """The starting selection holds as many candidates as the size has new base tuples, ascending, and with the size
    below's base tuples it holds exactly 1 tuple in each LHS lane and tile of the size."""
    # --- arrange ----------------------
    if size.size_below is None:
        required_base_tuple_array = np.zeros((0, 2))
    else:
        required_base_tuple_array = _base_tuples_up_to(size.size_below)

    # --- act --------------------------
    solve = _solve(size, required_base_tuple_array, n_candidates_per_free_cell)
    start = solve.initial_new_selection

    # --- assert -----------------------
    assert start.size == size.n_new // 4
    assert np.array_equal(start, np.sort(start))
    base_tuple_array = np.vstack([required_base_tuple_array, solve.population.base_tuple_array[start]])
    size.check_lhs_lanes_and_tiles(tuple_array_of(base_tuple_array))


@pytest.mark.parametrize(
    "size, required_base_tuple_array, n_candidates_per_free_cell, n_candidates",
    [
        # The 6 free lanes of size 16 cross in 30 off-diagonal LHS cells, of which 9 lie in the size below's tile (u in
        # lane 0, 2 or 3, and v in lane 5, 6 or 7).
        (MCTuplesSize.SIZE_16, _BASE_4, 2, 2 * (30 - 9)),
        # Without a count, size 4 takes the default in each of its 2 free cells, the off-diagonal LHS cells of its 2
        # free lanes.
        (MCTuplesSize.SIZE_4, np.zeros((0, 2)), None, 2 * 36_864),
    ],
)
def test_the_population_holds_the_given_or_the_default_number_of_candidates_in_each_free_cell(
    size, required_base_tuple_array, n_candidates_per_free_cell, n_candidates
):
    """The population holds `n_candidates_per_free_cell` candidates in each free cell of the size, or, without it, the
    number that `MCTuplesCellSelectionSolve.default_n_candidates_per_free_cell` gives."""
    # --- act --------------------------
    solve = _solve(size, required_base_tuple_array, n_candidates_per_free_cell)

    # --- assert -----------------------
    assert solve.population.u.size == n_candidates


DEFAULT_N_CANDIDATES_PER_FREE_CELL_BY_SIZE = {
    MCTuplesSize.SIZE_4: 36_864,
    MCTuplesSize.SIZE_16: 4096,
    MCTuplesSize.SIZE_64: 256,
    MCTuplesSize.SIZE_256: 16,
    MCTuplesSize.SIZE_1024: 1,
}


def test_the_expected_default_n_candidates_per_free_cell_covers_every_size():
    """The cases of the default number of candidates per free cell cover every `MCTuplesSize`."""
    # --- act / assert -----------------
    assert set(DEFAULT_N_CANDIDATES_PER_FREE_CELL_BY_SIZE) == set(MCTuplesSize)


@pytest.mark.parametrize("size, n_candidates_per_free_cell", list(DEFAULT_N_CANDIDATES_PER_FREE_CELL_BY_SIZE.items()))
def test_the_default_gives_each_size_s_grid_of_free_lanes_the_same_number_of_candidates(
    size, n_candidates_per_free_cell
):
    """The default number of candidates per free cell is 1 at the largest size, and for every size, that number times
    the number of LHS cells of the size's free lanes is the same."""
    # --- act / assert -----------------
    assert MCTuplesCellSelectionSolve.default_n_candidates_per_free_cell(size) == n_candidates_per_free_cell
    n_cells = size.n_free_lower_half_lhs_lanes**2
    assert n_candidates_per_free_cell * n_cells == max(MCTuplesSize).n_free_lower_half_lhs_lanes ** 2
