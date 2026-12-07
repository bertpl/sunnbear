"""`MCTuplesIterationBudgets` applies its factor to each solve's base budget, rounds it, and keeps it at least 1."""

import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize
from sunnbear._core.benchmark.mc_tuples.construction.iteration_budgets import MCTuplesIterationBudgets


@pytest.mark.parametrize(
    "factor, size, n_cell_selection, n_refinement",
    [
        (1.0, MCTuplesSize.SIZE_4, 1160, 10000),
        (1.0, MCTuplesSize.SIZE_1024, 41960, 10000),
        (2.5, MCTuplesSize.SIZE_64, 8900, 25000),
        (0.0001, MCTuplesSize.SIZE_4, 1, 1),  # The cell selection's budget rounds to 0 and is kept at 1.
    ],
)
def test_the_iterations_per_worker_are_the_factor_times_the_base_budget(factor, size, n_cell_selection, n_refinement):
    """The cell selection gets `factor * (1000 + 40 * size)` and the refinement `factor * 10000` iterations per worker,
    rounded and at least 1."""
    # --- arrange ----------------------
    budgets = MCTuplesIterationBudgets(iteration_budget_factor=factor)

    # --- act / assert -----------------
    assert budgets.n_cell_selection_iterations_per_worker(size) == n_cell_selection
    assert budgets.n_refinement_iterations_per_worker(size) == n_refinement


@pytest.mark.parametrize("factor", [0.0, -1.0])
def test_a_factor_that_is_not_above_0_is_refused(factor):
    """A factor of 0 or below raises a `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="iteration_budget_factor must be above 0"):
        MCTuplesIterationBudgets(iteration_budget_factor=factor)
