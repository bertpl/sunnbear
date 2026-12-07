"""`MCTuplesConstructionSettings` holds the arguments of 1 construction of the nested tuple set."""

import math
from dataclasses import dataclass

import numpy as np

from sunnbear._core.benchmark.mc_tuples.core import MCTuplesSize

from .iteration_budgets import MCTuplesIterationBudgets
from .solve import MCTuplesSolveSettings

# `generate_mc_tuples`, `MCTuplesConstructionSettings` and `scripts/generate_mc_tuples.py` take their argument defaults
# from these constants, so that the 3 cannot drift apart; `generate_mc_tuples` documents each argument.
DEFAULT_N_WORKERS = 32
DEFAULT_SEED = 42
# With 256 candidates per base tuple, the 2 refinements place a tuple to within about 1/128 of an LHS lane
# (`MCTuplesConstructionSettings.refinement_square_widths_in_lanes`).
DEFAULT_N_REFINEMENT_CANDIDATES_PER_BASE_TUPLE = 256


# ==================================================================================================
#  MCTuplesConstructionSettings
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MCTuplesConstructionSettings:
    """`MCTuplesConstructionSettings` holds the arguments of 1 construction; `generate_mc_tuples` documents each one."""

    iteration_budget_factor: float
    n_workers: int = DEFAULT_N_WORKERS
    seed: int = DEFAULT_SEED
    max_size: MCTuplesSize = MCTuplesSize.SIZE_1024
    n_cell_selection_candidates_per_free_cell: int | None = None
    n_refinement_candidates_per_base_tuple: int = DEFAULT_N_REFINEMENT_CANDIDATES_PER_BASE_TUPLE

    def __post_init__(self) -> None:
        """Check the settings, and store `max_size` as a member of `MCTuplesSize`.

        Raises:
            ValueError: If any of these holds:

                - `iteration_budget_factor` is not above 0;
                - `n_workers`, `n_cell_selection_candidates_per_free_cell` or `n_refinement_candidates_per_base_tuple`
                  is below 1;
                - `max_size` is not 1 of `MCTuplesSize`.
        """
        # Building the iteration budgets checks the factor.
        MCTuplesIterationBudgets(iteration_budget_factor=self.iteration_budget_factor)
        if self.n_workers < 1:
            raise ValueError(f"n_workers must be at least 1 (got {self.n_workers}).")
        if (
            self.n_cell_selection_candidates_per_free_cell is not None
            and self.n_cell_selection_candidates_per_free_cell < 1
        ):
            raise ValueError(
                "n_cell_selection_candidates_per_free_cell must be at least 1 "
                f"(got {self.n_cell_selection_candidates_per_free_cell})."
            )
        if self.n_refinement_candidates_per_base_tuple < 1:
            raise ValueError(
                "n_refinement_candidates_per_base_tuple must be at least 1 "
                f"(got {self.n_refinement_candidates_per_base_tuple})."
            )
        object.__setattr__(self, "max_size", MCTuplesSize(self.max_size))

    @property
    def iteration_budgets(self) -> MCTuplesIterationBudgets:
        """Return the iterations per max-div worker of every solve, at `iteration_budget_factor`."""
        return MCTuplesIterationBudgets(iteration_budget_factor=self.iteration_budget_factor)

    @property
    def refinement_square_widths_in_lanes(self) -> tuple[float, ...]:
        """Return the width of each refinement's squares, in LHS lanes of the size, in the order of the refinements.

        Refinement 1 searches the base tuple's whole LHS cell, 1 lane wide. Its
        `n = n_refinement_candidates_per_base_tuple` candidates lie about `1 / sqrt(n)` lanes apart, so the best
        position in the cell lies within about that distance of the candidate that refinement 1 picks.

        Refinement 2 therefore searches a square twice that wide, `2 / sqrt(n)` lanes, but at most 1 lane. Its `n`
        candidates then lie about `2 / n` lanes apart. A single refinement would need about `n^2 / 4` candidates per
        base tuple for that precision, and the time of a max-div iteration grows with the population.
        """
        return (1.0, min(1.0, 2 / math.sqrt(self.n_refinement_candidates_per_base_tuple)))

    def new_solve_settings(self) -> MCTuplesSolveSettings:
        """Return the settings that the construction's max-div solves share, with a new generator seeded with `seed`."""
        return MCTuplesSolveSettings(n_workers=self.n_workers, seed=self.seed, rng=np.random.default_rng(self.seed))
