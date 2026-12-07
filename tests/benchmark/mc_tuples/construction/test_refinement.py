"""`MCTuplesRefinementSolve` requires exactly 1 selected candidate among each new base tuple and the candidates of its
square, keeps every candidate in its base tuple's LHS cell, and starts from the previous solve's base tuples."""

import numpy as np
import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, MCTuplesSolveResult
from sunnbear._core.benchmark.mc_tuples.construction.iteration_budgets import MCTuplesIterationBudgets
from sunnbear._core.benchmark.mc_tuples.construction.refinement import MCTuplesRefinementSolve
from sunnbear._core.benchmark.mc_tuples.construction.solve import INCLUSION_CONSTRAINT_WEIGHT, MCTuplesSolveSettings

# The base tuples use 32 lower-half LHS lanes of size 1024, 16 apart: the 4 base tuples of size 16 take the first 8, the
# 12 new base tuples of size 64 the other 24; u lies in the even ones, v in the odd ones.
_LANES = 5 + 16 * np.arange(32)
_BASE_16 = np.column_stack([_LANES[0:8:2] + 0.5, _LANES[1:8:2] + 0.25]) / 1024
_NEW_OF_SIZE_64 = np.column_stack([_LANES[8::2] + 0.5, _LANES[9::2] + 0.25]) / 1024

_N_CANDIDATES_PER_BASE_TUPLE = 8


def _solve(square_width_in_lanes: float = 1.0) -> MCTuplesRefinementSolve:
    """Return a refinement of size 64 on `_BASE_16`, with `_NEW_OF_SIZE_64` as the previous solve's new base tuples."""
    previous_solve_result = MCTuplesSolveResult(
        name="cell selection", base_tuple_array=np.vstack([_BASE_16, _NEW_OF_SIZE_64]), solution=None
    )
    return MCTuplesRefinementSolve(
        name="refinement 1",
        n_candidates_per_base_tuple=_N_CANDIDATES_PER_BASE_TUPLE,
        square_width_in_lanes=square_width_in_lanes,
        previous_solve_result=previous_solve_result,
        size=MCTuplesSize.SIZE_64,
        solve_settings=MCTuplesSolveSettings(n_workers=1, seed=42, rng=np.random.default_rng(5)),
        iteration_budgets=MCTuplesIterationBudgets(iteration_budget_factor=1.0),
    )


def test_constraints_hold_1_new_base_tuple_per_square_and_the_dummy_rotational_sibling_tuple_and_the_size_below():
    """Size 64 gets 1 constraint per new base tuple, each over that base tuple and its 8 candidates, and the weighted
    constraint that keeps the dummy rotational sibling tuple and the 4 base tuples of the size below."""
    # --- act --------------------------
    constraints = _solve()._constraints()

    # --- assert -----------------------
    assert len(constraints) == 12 + 1
    for i_block, constraint in enumerate(constraints[:-1]):
        assert constraint.int_set == set(range(5 + 9 * i_block, 5 + 9 * (i_block + 1)))
        assert constraint.min_count == constraint.max_count == 1
    inclusion = constraints[-1]
    assert inclusion.int_set == set(range(5))
    assert inclusion.weight == INCLUSION_CONSTRAINT_WEIGHT


def test_the_starting_selection_is_the_previous_solve_s_new_base_tuples():
    """The starting selection holds the first candidate of each block, which is the previous solve's new base tuple."""
    # --- act --------------------------
    solve = _solve()

    # --- assert -----------------------
    assert solve.initial_new_selection.tolist() == (9 * np.arange(12)).tolist()
    assert np.array_equal(solve.population.base_tuple_array[solve.initial_new_selection], _NEW_OF_SIZE_64)
    assert solve.name == "refinement 1"


@pytest.mark.parametrize("square_width_in_lanes", [1.0, 0.125])
def test_every_candidate_lies_in_its_base_tuple_s_lhs_cell_of_the_size(square_width_in_lanes):
    """Each candidate lies in the same LHS lane of size 64, along u and along v, as the new base tuple of its block."""
    # --- act --------------------------
    solve = _solve(square_width_in_lanes)

    # --- assert -----------------------
    lanes = MCTuplesSize.SIZE_64.lhs_lane_indices(solve.population.base_tuple_array).reshape(12, 9, 2)
    assert np.array_equal(lanes, np.broadcast_to(lanes[:, :1, :], lanes.shape))
