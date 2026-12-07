"""`MCTuplesConstructionSettings` stores `max_size` as a member of `MCTuplesSize`, and gives the iteration budgets of
its factor and the widths of the refinements' squares; `test_generate.py` covers the rejected arguments through
`generate_mc_tuples`."""

import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesConstructionSettings, MCTuplesSize
from sunnbear._core.benchmark.mc_tuples.construction.iteration_budgets import MCTuplesIterationBudgets


def test_the_settings_store_max_size_as_a_member_and_give_the_iteration_budgets_of_their_factor():
    """An int `max_size` becomes its `MCTuplesSize` member, and `iteration_budgets` carries the settings' factor."""
    # --- act --------------------------
    settings = MCTuplesConstructionSettings(iteration_budget_factor=2.5, max_size=64)

    # --- assert -----------------------
    assert settings.max_size is MCTuplesSize.SIZE_64
    assert settings.iteration_budgets == MCTuplesIterationBudgets(iteration_budget_factor=2.5)


@pytest.mark.parametrize(
    "n_refinement_candidates_per_base_tuple, widths",
    [
        (256, (1.0, 0.125)),  # the 256 candidates lie 1/16 lane apart, so refinement 2's square is 2/16 = 1/8 lane wide
        (64, (1.0, 0.25)),
        (2, (1.0, 1.0)),  # at n = 2, 2 / sqrt(2) is above 1, so refinement 2 also searches the whole LHS cell
    ],
)
def test_the_refinement_squares_are_the_lhs_cell_then_twice_the_spacing_of_its_candidates(
    n_refinement_candidates_per_base_tuple, widths
):
    """Refinement 1 searches a square of 1 LHS lane, and refinement 2 one of `2 / sqrt(n)` lanes, at most 1, with `n`
    candidates per base tuple."""
    # --- act --------------------------
    settings = MCTuplesConstructionSettings(
        iteration_budget_factor=1.0, n_refinement_candidates_per_base_tuple=n_refinement_candidates_per_base_tuple
    )

    # --- assert -----------------------
    assert settings.refinement_square_widths_in_lanes == widths
