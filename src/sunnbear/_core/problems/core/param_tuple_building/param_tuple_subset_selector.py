"""`ParamTupleSubsetSelector` lets the library max-div pick the best subset of a pool of parameter tuples.

max-div picks, from a set of items, a subset whose items lie as far apart as possible, under constraints on the picked
items. Here, the items are the combinations of a `ParamTuplePool`. `ParamTupleSubsetProblem` defines the distances, the
objective and the constraints.

The solve starts from an empty subset. max-div adds 1 combination at a time, chosen at random but far from those already
picked, and prefers combinations that an unmet constraint needs. Its iterations then improve the subset by swapping
picked combinations for others.

max-div does not guarantee the same result on every platform, because the order in which its compiled code adds numbers
can differ. A few subsets can therefore differ on another platform, or with another version of max-div or numba.
"""

from dataclasses import dataclass

import numpy as np
from max_div import MaxDivProblem
from max_div.solver import (
    DistanceStorageType,
    InitializationStrategy,
    MaxDivSolverBuilder,
    Verbosity,
    iterations,
)

from .param_tuple_subset_problem import ParamTupleSubsetProblem

_SEED = 1


# ==================================================================================================
#  ParamTupleSubsetSelector
# ==================================================================================================
@dataclass(frozen=True, kw_only=True, eq=False)
class ParamTupleSubsetSelector:
    """`ParamTupleSubsetSelector` lets max-div solve a `ParamTupleSubsetProblem`.

    Attributes:
        problem: The pool to pick from, the number of combinations to pick, the objective and the constraints.
        n_iterations_per_tuple: The number of max-div iterations per picked combination. More iterations make the subset
            a little more even, and take longer.
    """

    problem: ParamTupleSubsetProblem
    n_iterations_per_tuple: int

    def select_combination_indices(self) -> tuple[int, ...]:
        """Return the picked combinations, as ascending indices into the recipe's combinations.

        The solve has a fixed seed and a fixed number of iterations, so equal problems give the same combinations on 1
        machine. If the pool holds exactly as many combinations as are asked for, all are returned without a solve.
        """
        pool, n_tuples = self.problem.pool, self.problem.n_tuples
        if n_tuples == len(pool.combination_indices):
            i_selected = np.arange(n_tuples)
        else:
            i_selected = self._solve_max_div_problem()
        return tuple(pool.combination_indices[i_selected].tolist())

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _solve_max_div_problem(self) -> np.ndarray:
        """Return the indices of the pool's rows that max-div picks, ascending."""
        max_div_problem = MaxDivProblem.new(
            self.problem.compute_vectors(),
            self.problem.n_tuples,
            distance_metric=self.problem.distance_metric_over_all_params(),
            diversity_metric=self.problem.diversity_metric(),
            constraints=self.problem.constraints(),
        )
        # By default, max-div would start from a selection that an interior-point solver computes. The rounding errors
        # of that solver can differ between 2 equal solves on the same machine, so the 2 solves could pick different
        # combinations.
        initialization_strategy = InitializationStrategy.constraint_aware_diverse(batch_size=1, nc=1)
        # a distance over a few parameters costs little to compute, so a distance matrix would mostly cost memory
        solver = (
            MaxDivSolverBuilder(max_div_problem)
            .with_preset(iterations(self.n_iterations_per_tuple * self.problem.n_tuples))
            .set_initialization_strategy(initialization_strategy)
            .with_distance_storage(DistanceStorageType.LAZY)
            .with_seed(_SEED)
            .build()
        )
        return np.sort(np.asarray(solver.solve(verbosity=Verbosity.SILENT).i_selected))
