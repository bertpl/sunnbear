"""`MCTuplesConstructionSettings` stores `max_size` as a member of `MCTuplesSize`, and gives the iteration budgets of
its factor; `test_generate.py` covers the rejected arguments through `generate_mc_tuples`."""

from sunnbear._core.benchmark.mc_tuples import MCTuplesConstructionSettings, MCTuplesSize
from sunnbear._core.benchmark.mc_tuples.construction.iteration_budgets import MCTuplesIterationBudgets


def test_the_settings_store_max_size_as_a_member_and_give_the_iteration_budgets_of_their_factor():
    """An int `max_size` becomes its `MCTuplesSize` member, and `iteration_budgets` carries the settings' factor."""
    # --- act --------------------------
    settings = MCTuplesConstructionSettings(iteration_budget_factor=2.5, max_size=64)

    # --- assert -----------------------
    assert settings.max_size is MCTuplesSize.SIZE_64
    assert settings.iteration_budgets == MCTuplesIterationBudgets(iteration_budget_factor=2.5)
