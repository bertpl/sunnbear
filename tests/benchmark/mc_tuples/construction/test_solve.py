"""`MCTuplesSolve` checks the size's tuples after every solve, and `MCTuplesSolveResult` gives a solve's tuples and the
solve's name as file names use it."""

import numpy as np
import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesConstructionError, MCTuplesSize, MCTuplesSolveResult
from sunnbear._core.benchmark.mc_tuples.construction.cell_selection import MCTuplesCellSelectionSolve
from sunnbear._core.benchmark.mc_tuples.construction.iteration_budgets import MCTuplesIterationBudgets
from sunnbear._core.benchmark.mc_tuples.construction.refinement import MCTuplesRefinementSolve
from sunnbear._core.benchmark.mc_tuples.construction.rotations import tuple_array_of
from sunnbear._core.benchmark.mc_tuples.construction.solve import MCTuplesSolveSettings

# The smallest size's only base tuple has u in LHS lane 1 of size 16 and v in LHS lane 4, so it lies in tile 1 of size
# 16.
_BASE_4 = np.array([[0.1, 0.3]])


def _cell_selection_of_size_16() -> MCTuplesCellSelectionSolve:
    """Return the cell selection of size 16 on `_BASE_4`."""
    return MCTuplesCellSelectionSolve(
        n_candidates_per_free_cell=8,
        required_base_tuple_array=_BASE_4,
        size=MCTuplesSize.SIZE_16,
        solve_settings=MCTuplesSolveSettings(n_workers=1, seed=42, rng=np.random.default_rng(5)),
        iteration_budgets=MCTuplesIterationBudgets(iteration_budget_factor=1.0),
    )


# ==================================================================================================
#  The check after every solve
# ==================================================================================================
def test_the_check_returns_the_size_s_base_tuples_of_a_valid_selection():
    """The starting selection of size 16, with the dummy rotational sibling tuple and the size below's base tuple,
    passes the check, which returns the size below's base tuple followed by the selected new base tuples."""
    # --- arrange ----------------------
    solve = _cell_selection_of_size_16()
    new = solve.initial_new_selection

    # --- act --------------------------
    base_tuple_array = solve._checked_base_tuple_array(np.concatenate([[0, 1], 2 + new]))

    # --- assert -----------------------
    assert np.array_equal(base_tuple_array, np.vstack([_BASE_4, solve.population.base_tuple_array[new]]))


def test_the_check_refuses_a_selection_without_the_dummy_rotational_sibling_tuple():
    """A size-16 selection that leaves out the dummy rotational sibling tuple, index 0, raises an error that names the
    size and the solve."""
    # --- arrange ----------------------
    solve = _cell_selection_of_size_16()

    # --- act / assert -----------------
    with pytest.raises(
        MCTuplesConstructionError,
        match="Size 16, cell selection: 1 of the dummy rotational sibling tuple and the size below's base tuples",
    ):
        solve._checked_base_tuple_array(np.arange(1, 6))


def test_the_check_refuses_a_selection_that_leaves_an_lhs_lane_without_exactly_1_tuple():
    """A size-16 selection that swaps 1 candidate of the starting selection for another candidate in the same tile and
    v lane, but in another u lane, raises an error that names the size, the solve and the LHS lanes along u."""
    # --- arrange ----------------------
    solve = _cell_selection_of_size_16()
    new = solve.initial_new_selection.copy()
    u, v = solve.population.u, solve.population.v
    lhs_lane_indices = MCTuplesSize.SIZE_16.lhs_lane_indices
    tiles = MCTuplesSize.SIZE_16.tile_indices(u, v)
    is_in_same_tile_and_v_lane = (tiles == tiles[new[0]]) & (lhs_lane_indices(v) == lhs_lane_indices(v)[new[0]])
    new[0] = np.flatnonzero(is_in_same_tile_and_v_lane & (lhs_lane_indices(u) != lhs_lane_indices(u)[new[0]]))[0]

    # --- act / assert -----------------
    with pytest.raises(
        MCTuplesConstructionError, match="Size 16, cell selection: LHS lanes along u that do not hold exactly 1 tuple"
    ):
        solve._checked_base_tuple_array(np.concatenate([[0, 1], 2 + np.sort(new)]))


def test_the_check_refuses_a_refinement_that_puts_2_new_base_tuples_in_1_lhs_cell():
    """A refinement of size 16 that takes 2 candidates of the first new base tuple's LHS cell, and none of the second's,
    puts 2 values in 1 LHS lane, which the check refuses."""
    # --- arrange ----------------------
    cell_selection = _cell_selection_of_size_16()
    cell_selection_result = MCTuplesSolveResult(
        name="cell selection",
        base_tuple_array=np.vstack(
            [_BASE_4, cell_selection.population.base_tuple_array[cell_selection.initial_new_selection]]
        ),
        solution=None,
    )
    refinement = MCTuplesRefinementSolve(
        name="refinement 1",
        n_candidates_per_base_tuple=8,
        square_width_in_lanes=1.0,
        previous_solve_result=cell_selection_result,
        size=MCTuplesSize.SIZE_16,
        solve_settings=MCTuplesSolveSettings(n_workers=1, seed=42, rng=np.random.default_rng(6)),
        iteration_budgets=MCTuplesIterationBudgets(iteration_budget_factor=1.0),
    )
    new = refinement.initial_new_selection.copy()
    new[1] = 1

    # --- act / assert -----------------
    with pytest.raises(MCTuplesConstructionError, match="Size 16, refinement 1: LHS lanes along u"):
        refinement._checked_base_tuple_array(np.concatenate([[0, 1], 2 + np.sort(new)]))


# ==================================================================================================
#  MCTuplesSolveResult
# ==================================================================================================
def test_a_solve_result_gives_the_tuples_of_its_base_tuples_and_its_name_for_file_names():
    """A solve result's `tuple_array` holds each base tuple with its 3 rotations, and its `snake_case_name` joins the
    words of its name with underscores."""
    # --- arrange ----------------------
    base_tuple_array = np.array([[0.1, 0.3], [0.2, 0.05]])

    # --- act --------------------------
    result = MCTuplesSolveResult(name="cell selection", base_tuple_array=base_tuple_array, solution=None)

    # --- assert -----------------------
    assert np.array_equal(result.tuple_array, tuple_array_of(base_tuple_array))
    assert result.snake_case_name == "cell_selection"
