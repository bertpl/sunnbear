"""`MCTuplesIterationBudgets` sets how many iterations each max-div worker of a size's solves runs."""

from dataclasses import dataclass

from sunnbear._core.benchmark.mc_tuples.core import MCTuplesSize


# ==================================================================================================
#  MCTuplesIterationBudgets
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MCTuplesIterationBudgets:
    """`MCTuplesIterationBudgets` holds the iterations per max-div worker of every solve of a construction.

    Each solve's iterations per worker are its base budget times `iteration_budget_factor`, rounded to an integer and at
    least 1:

    - the cell selection's base budget is `1000 + size^2 / 20`, because the number of free cells that it chooses from
      grows with the square of the size. The sizes up to 256 reach their best score well within this budget, and
      size 1024, which still gains from more iterations, gets most of the time;
    - each refinement's base budget is `5000` at every size: a refinement needs few iterations per new base tuple, and
      the time of each iteration grows about in proportion to the population, so a constant budget already gives a
      larger size a longer refinement.

    Attributes:
        iteration_budget_factor: The factor on every solve's base budget, above 0; `generate_mc_tuples` states the
            wall-clock time of a factor.
    """

    iteration_budget_factor: float

    def __post_init__(self) -> None:
        """Check the factor.

        Raises:
            ValueError: If `iteration_budget_factor` is not above 0.
        """
        if not self.iteration_budget_factor > 0:
            raise ValueError(f"iteration_budget_factor must be above 0 (got {self.iteration_budget_factor}).")

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    def n_cell_selection_iterations_per_worker(self, size: MCTuplesSize) -> int:
        """Return the iterations of each max-div worker of the cell selection of `size`."""
        return self._apply_factor(1000 + int(size) ** 2 / 20)

    def n_refinement_iterations_per_worker(self, size: MCTuplesSize) -> int:
        """Return the iterations of each max-div worker of each refinement of `size`, the same at every size."""
        return self._apply_factor(5000)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _apply_factor(self, base_budget: float) -> int:
        """Return `iteration_budget_factor * base_budget`, rounded to an integer and at least 1."""
        return max(1, round(self.iteration_budget_factor * base_budget))
