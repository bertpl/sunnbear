"""`MCTuplesIterationBudgets` applies its factor to each solve's base budget, rounds it, and keeps it at least 1."""

import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize
from sunnbear._core.benchmark.mc_tuples.construction.iteration_budgets import MCTuplesIterationBudgets


@pytest.mark.parametrize(
    "factor, size, n_cell_selection, n_refinement",
    [
        (1.0, MCTuplesSize.SIZE_4, 1001, 5000),  # 1000.8, rounded
        (1.0, MCTuplesSize.SIZE_1024, 53429, 5000),  # 53428.8, rounded
        (2.5, MCTuplesSize.SIZE_64, 3012, 12500),  # 2.5 * 1204.8 = 3012
        (0.0001, MCTuplesSize.SIZE_4, 1, 1),  # Both budgets round to 0 and are kept at 1.
    ],
)
def test_the_iterations_per_worker_are_the_factor_times_the_base_budget(factor, size, n_cell_selection, n_refinement):
    """The cell selection gets `factor * (1000 + size^2 / 20)` and each refinement `factor * 5000` iterations per
    worker, rounded and at least 1."""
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
