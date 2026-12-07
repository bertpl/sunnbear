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

    - the cell selection's base budget is `1000 + 40 * size`, because its work grows with the number of new tuples
      that it picks;
    - the refinement's base budget is `10000` at every size: its population grows with the number of new tuples, and
      the time of each iteration grows about in proportion to the population, so a constant budget already gives a
      larger size a longer refinement.

    Attributes:
        iteration_budget_factor: The factor on every solve's base budget, above 0. A factor of 1 takes about 1 h on a
            machine with 16 cores at the construction's default arguments, and the time grows in proportion to it.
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
        return self._apply_factor(1000 + 40 * int(size))

    def n_refinement_iterations_per_worker(self, size: MCTuplesSize) -> int:
        """Return the iterations of each max-div worker of the refinement of `size`, the same at every size."""
        return self._apply_factor(10000)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _apply_factor(self, base_budget: int) -> int:
        """Return `iteration_budget_factor * base_budget`, rounded to an integer and at least 1."""
        return max(1, round(self.iteration_budget_factor * base_budget))
