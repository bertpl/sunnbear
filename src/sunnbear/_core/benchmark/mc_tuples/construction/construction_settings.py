"""`MCTuplesConstructionSettings` holds the arguments of 1 construction of the nested tuple set."""

from dataclasses import dataclass

from sunnbear._core.benchmark.mc_tuples.core import MCTuplesSize

from .iteration_budgets import MCTuplesIterationBudgets

# `generate_mc_tuples`, `MCTuplesConstructionSettings` and `scripts/generate_mc_tuples.py` take their argument defaults
# from these constants, so that the 3 cannot drift apart; `generate_mc_tuples` documents each argument.
DEFAULT_N_WORKERS = 32
DEFAULT_SEED = 42
# The default population is the number of LHS cells where 2 free lanes of the largest size cross, so that the largest
# size's cell selection gets exactly 1 candidate in each LHS cell that it can pick.
#
# At every smaller size, the number of LHS cells where 2 of that size's free lanes cross divides the population
# exactly, so `MCTuplesPopulation.draw_in_off_diagonal_cells` gives each of those LHS cells the same number of
# candidates.
#
# A max-div iteration takes time in proportion to the population. More candidates per LHS cell would only add a choice
# of positions inside a cell, which the refinement makes anyway, and fewer would leave LHS cells that the cell
# selection cannot pick.
DEFAULT_N_POPULATION = max(MCTuplesSize).n_free_lower_half_lhs_lanes ** 2
DEFAULT_N_REFINEMENT_RANDOM_CANDIDATES_PER_CELL = 256


# ==================================================================================================
#  MCTuplesConstructionSettings
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MCTuplesConstructionSettings:
    """`MCTuplesConstructionSettings` holds the arguments of 1 construction; `generate_mc_tuples` documents each one.

    Attributes:
        iteration_budget_factor: The factor on every solve's iterations per worker, above 0
            (`MCTuplesIterationBudgets`).
        n_workers: The number of max-div workers per solve, at least 1.
        seed: The seed of every random draw and of every max-div solve.
        max_size: The largest size to build, 1 of `MCTuplesSize`.
        n_population: The number of candidate base tuples drawn for each size's cell selection, at least 1.
        n_refinement_random_candidates_per_cell: The number of random candidate base tuples that the refinement draws
            per new base tuple, at least 1.
    """

    iteration_budget_factor: float
    n_workers: int = DEFAULT_N_WORKERS
    seed: int = DEFAULT_SEED
    max_size: MCTuplesSize = MCTuplesSize.SIZE_1024
    n_population: int = DEFAULT_N_POPULATION
    n_refinement_random_candidates_per_cell: int = DEFAULT_N_REFINEMENT_RANDOM_CANDIDATES_PER_CELL

    def __post_init__(self) -> None:
        """Check the settings, and store `max_size` as a member of `MCTuplesSize`.

        Raises:
            ValueError: If any of these holds:

                - `iteration_budget_factor` is not above 0;
                - `n_workers`, `n_population` or `n_refinement_random_candidates_per_cell` is below 1;
                - `max_size` is not 1 of `MCTuplesSize`.
        """
        # Building the iteration budgets checks the factor.
        MCTuplesIterationBudgets(iteration_budget_factor=self.iteration_budget_factor)
        if self.n_workers < 1:
            raise ValueError(f"n_workers must be at least 1 (got {self.n_workers}).")
        if self.n_population < 1:
            raise ValueError(f"n_population must be at least 1 (got {self.n_population}).")
        if self.n_refinement_random_candidates_per_cell < 1:
            raise ValueError(
                "n_refinement_random_candidates_per_cell must be at least 1 "
                f"(got {self.n_refinement_random_candidates_per_cell})."
            )
        object.__setattr__(self, "max_size", MCTuplesSize(self.max_size))

    @property
    def iteration_budgets(self) -> MCTuplesIterationBudgets:
        """Return the iterations per max-div worker of every solve, at `iteration_budget_factor`."""
        return MCTuplesIterationBudgets(iteration_budget_factor=self.iteration_budget_factor)
