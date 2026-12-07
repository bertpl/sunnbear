"""`MCTuplesRefinementSolve` requires 1 new base tuple in each new base tuple's LHS cell of the largest size, starts
from the cell selection's base tuples, and takes its iterations per worker from `MCTuplesIterationBudgets`."""

import numpy as np

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize
from sunnbear._core.benchmark.mc_tuples.construction.iteration_budgets import MCTuplesIterationBudgets
from sunnbear._core.benchmark.mc_tuples.construction.refinement import MCTuplesRefinementSolve
from sunnbear._core.benchmark.mc_tuples.construction.solve import INCLUSION_CONSTRAINT_WEIGHT, MCTuplesSolveSettings

# The base tuples use 32 lower-half LHS lanes of size 1024, 16 apart: the 4 base tuples of size 16 take the first 8, the
# 12 new base tuples of size 64 the other 24; u lies in the even ones, v in the odd ones.
_LANES = 5 + 16 * np.arange(32)
_BASE_16 = np.column_stack([_LANES[0:8:2] + 0.5, _LANES[1:8:2] + 0.25]) / 1024
_NEW_OF_SIZE_64 = np.column_stack([_LANES[8::2] + 0.5, _LANES[9::2] + 0.25]) / 1024

_N_RANDOM_CANDIDATES_PER_CELL = 8


def _solve() -> MCTuplesRefinementSolve:
    """Return the refinement of size 64 on `_BASE_16`, with `_NEW_OF_SIZE_64` as the new base tuples."""
    return MCTuplesRefinementSolve(
        n_random_candidates_per_cell=_N_RANDOM_CANDIDATES_PER_CELL,
        cell_selection_base_tuple_array=np.vstack([_BASE_16, _NEW_OF_SIZE_64]),
        size=MCTuplesSize.SIZE_64,
        settings=MCTuplesSolveSettings(n_workers=1, seed=42, rng=np.random.default_rng(5)),
        iteration_budgets=MCTuplesIterationBudgets(iteration_budget_factor=1.0),
    )


def test_constraints_hold_1_new_base_tuple_per_lhs_cell_and_the_dummy_rotational_sibling_tuple_and_the_size_below():
    """Size 64 gets 1 constraint per LHS cell of its 12 new base tuples, each over that cell's 9 candidates, and the
    weighted constraint that keeps the dummy rotational sibling tuple and the 4 base tuples of the size below."""
    # --- act --------------------------
    constraints = _solve()._constraints()

    # --- assert -----------------------
    assert len(constraints) == 12 + 1
    for cell, constraint in enumerate(constraints[:-1]):
        assert constraint.int_set == set(range(5 + 9 * cell, 5 + 9 * (cell + 1)))
        assert constraint.min_count == constraint.max_count == 1
    inclusion = constraints[-1]
    assert inclusion.int_set == set(range(5))
    assert inclusion.weight == INCLUSION_CONSTRAINT_WEIGHT


def test_the_starting_selection_is_the_cell_selection_s_new_base_tuples():
    """The starting selection holds the first candidate of each LHS cell, which is the cell selection's new base tuple
    in that cell."""
    # --- act --------------------------
    solve = _solve()

    # --- assert -----------------------
    assert solve.initial_new_selection.tolist() == (9 * np.arange(12)).tolist()
    assert np.array_equal(solve.population.base_tuple_array[solve.initial_new_selection], _NEW_OF_SIZE_64)


def test_the_refinement_takes_its_iterations_from_the_iteration_budgets():
    """The refinement of size 64 runs the iterations per worker that `MCTuplesIterationBudgets` returns."""
    # --- act --------------------------
    solve = _solve()

    # --- assert -----------------------
    expected = MCTuplesIterationBudgets(iteration_budget_factor=1.0).n_refinement_iterations_per_worker(
        MCTuplesSize.SIZE_64
    )
    assert solve.n_iterations_per_worker == expected
    assert solve.name == "refinement"
