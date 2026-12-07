"""`MCTuplesSolve` is 1 max-div solve of a size: the cell selection or the refinement.

A candidate of the max-div problem is a base tuple, which stands for its 4 tuples (`rotations`), so a size of `S`
tuples selects `S/4` base tuples. Each solve picks the size's new base tuples from its own population of candidates.
The candidates of the max-div problem are, in this order:

1. the dummy rotational sibling tuple (`distances`);
2. the size below's base tuples;
3. the population.

The objective is the geomean of 2 gpq terms at `GPQ_LEVEL` over the nearest-neighbor distances (`distances`):

- along the axes, with weight 2: one metric covers both axes, because the nearest-neighbor distances along u and
  along v are the same values;
- in squared L2, with weight 1.

The axis term stands for both u and v, so the weights make the objective that of 3 equal terms, along u, along v and in
squared L2.

Each solve's subclass computes the following inputs in its own constructor and passes them to `MCTuplesSolve`'s
constructor:

- its population;
- its constraints on the new base tuples;
- its starting selection;
- its iterations per worker.

The `generate` module names the subclasses and the order in which they run.

Besides the subclass's constraints, a weighted constraint keeps the dummy rotational sibling tuple and every base tuple
of the size below (`INCLUSION_CONSTRAINT_WEIGHT`).

max-div satisfies its constraints before it raises the diversity score, so it finds a selection that meets every
constraint within its first iterations. An iteration budget that runs out before max-div meets every constraint leaves
a constraint unmet, so `run` checks 2 things after every solve:

- the selection keeps the dummy rotational sibling tuple and the size below's base tuples;
- the size holds exactly 1 tuple in each of its LHS lanes and tiles.

That check also covers each subclass's own constraints: a refinement that leaves 2 new base tuples in 1 LHS cell of
the largest size puts 2 values in 1 LHS lane of the size.
"""

import warnings
from dataclasses import dataclass, replace

import numpy as np
from max_div import Constraint, MaxDivProblem
from max_div.metrics import DiversityMetric, HybridDiversityMetric
from max_div.solver import (
    DistanceStorageType,
    ParallelMaxDivSolution,
    ParallelMaxDivSolverBuilder,
    ParallelSolvingWarning,
    Verbosity,
    iterations,
)

from sunnbear._core.benchmark.mc_tuples.core import GPQ_LEVEL, MCTuplesSize

from .distances import (
    BASE_TUPLE_SQUARED_L2_DISTANCE_METRIC,
    BASE_TUPLE_VALUE_DISTANCE_METRIC,
    DUMMY_ROTATIONAL_SIBLING_TUPLE,
)
from .exceptions import MCTuplesConstructionError
from .population import MCTuplesPopulation
from .rotations import tuple_array_of

# The constraint that keeps the dummy rotational sibling tuple and the size below outweighs the other constraints, so
# max-div meets it first.
INCLUSION_CONSTRAINT_WEIGHT = 10.0


# ==================================================================================================
#  MCTuplesSolve
# ==================================================================================================
class MCTuplesSolve:
    """`MCTuplesSolve` is 1 max-div solve that picks the new base tuples of 1 size from a population of candidates.

    Attributes:
        name: The solve's name, such as "cell selection", which its result and its error messages use.
        population: The solve's candidate base tuples for the size's new base tuples.
        required_base_tuple_array: The base tuples of the size below, as an `(n, 2)` array; empty for the smallest
            size.
        size: The size under construction, in tuples.
        solve_settings: The shared settings of the construction's max-div solves (`MCTuplesSolveSettings`).
        new_base_tuple_constraints: The constraints on the new base tuples, as indices into the population.
        initial_new_selection: The starting selection of new candidates, ascending, as indices into the population.
        n_iterations_per_worker: The iterations of each max-div worker, at least 1.
    """

    def __init__(
        self,
        *,
        name: str,
        population: MCTuplesPopulation,
        required_base_tuple_array: np.ndarray,
        size: MCTuplesSize,
        solve_settings: "MCTuplesSolveSettings",
        new_base_tuple_constraints: list[Constraint],
        initial_new_selection: np.ndarray,
        n_iterations_per_worker: int,
    ) -> None:
        """Store the solve's inputs, which each subclass computes in its own constructor."""
        self.name = name
        self.population = population
        self.required_base_tuple_array = required_base_tuple_array
        self.size = size
        self.solve_settings = solve_settings
        self.new_base_tuple_constraints = new_base_tuple_constraints
        self.initial_new_selection = initial_new_selection
        self.n_iterations_per_worker = n_iterations_per_worker

    @property
    def n_always_selected_candidates(self) -> int:
        """Return how many candidates every selection holds.

        They are the dummy rotational sibling tuple and the size below's base tuples.
        """
        return 1 + self.required_base_tuple_array.shape[0]

    @property
    def n_new_base_tuples(self) -> int:
        """Return the number of base tuples that the size adds, a quarter of its new tuples."""
        return self.size.n_new // 4

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    def run(self) -> "MCTuplesSolveResult":
        """Run the solve, check the size's tuples, and return the solve's result.

        max-div runs `solve_settings.n_workers` workers, each starting from the dummy rotational sibling tuple, the size
        below's base tuples and `initial_new_selection`, and stops each worker after `n_iterations_per_worker`
        iterations.

        Raises:
            MCTuplesConstructionError: If the selection misses the dummy rotational sibling tuple or a base tuple of the
                size below, or the size's tuples do not hold exactly 1 tuple in each LHS lane and tile of the size,
                which can happen when the iterations per worker are too few for max-div to meet the constraints.
        """
        gpq = DiversityMetric.gpq_separation(GPQ_LEVEL)
        problem = MaxDivProblem.new(
            # max-div works on a float32 copy; the selected candidates are taken by index.
            np.vstack(
                [DUMMY_ROTATIONAL_SIBLING_TUPLE, self.required_base_tuple_array, self.population.base_tuple_array]
            ).astype(np.float32),
            k=self.n_always_selected_candidates + self.n_new_base_tuples,
            distance_metric=BASE_TUPLE_SQUARED_L2_DISTANCE_METRIC,
            # The weights (2, 1) make the objective that of 3 equal terms: along u, along v and in squared L2.
            diversity_metric=HybridDiversityMetric.geomean_of(
                gpq.over(BASE_TUPLE_VALUE_DISTANCE_METRIC), gpq, weights=(2.0, 1.0)
            ),
            constraints=self._constraints(),
        )
        initial_selection = np.concatenate(
            [
                np.arange(self.n_always_selected_candidates),
                self.n_always_selected_candidates + self.initial_new_selection,
            ]
        )
        with warnings.catch_warnings():
            # max-div warns when a solve runs 1 worker and when the workers outnumber the cores; both are deliberate
            # here: a caller such as a test may pass 1 worker, and more workers than cores search from more seeds.
            warnings.simplefilter("ignore", ParallelSolvingWarning)
            solver = (
                ParallelMaxDivSolverBuilder(problem)
                .with_seed(self.solve_settings.seed)
                .with_workers(iterations(self.n_iterations_per_worker), self.solve_settings.n_workers)
                .with_initial_selection(initial_selection)
                # Every checkpoint also stores its selection, so the solution shows how the selection changed.
                .with_intermediate_selections()
                .with_distance_storage(DistanceStorageType.LAZY)
                .build()
            )
        solution = solver.solve(verbosity=Verbosity.SILENT)
        base_tuple_array = self._checked_base_tuple_array(np.sort(np.asarray(solution.i_selected, dtype=np.int64)))
        return MCTuplesSolveResult(name=self.name, base_tuple_array=base_tuple_array, solution=solution)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _constraints(self) -> list[Constraint]:
        """Return the new base tuples' constraints, plus the weighted one that keeps the always-selected candidates.

        The population follows the always-selected candidates in the problem, so each index of
        `new_base_tuple_constraints` is shifted by `n_always_selected_candidates`.
        """
        offset = self.n_always_selected_candidates
        return [
            *(
                replace(constraint, int_set={offset + i for i in constraint.int_set})
                for constraint in self.new_base_tuple_constraints
            ),
            Constraint(
                int_set=set(range(self.n_always_selected_candidates)),
                min_count=self.n_always_selected_candidates,
                max_count=self.n_always_selected_candidates,
                weight=INCLUSION_CONSTRAINT_WEIGHT,
            ),
        ]

    def _checked_base_tuple_array(self, selection: np.ndarray) -> np.ndarray:
        """Return the size's base tuples that `selection` picks among the problem's candidates, after checking them.

        Returns:
            The size's base tuples, as a `(size / 4, 2)` array: the size below's base tuples first, then the selected
            new base tuples in ascending candidate order.

        Raises:
            MCTuplesConstructionError: If the dummy rotational sibling tuple or a base tuple of the size below is
                missing, or the size's tuples do not pass `MCTuplesSize.check_lhs_lanes_and_tiles`.
        """
        n_missing = self.n_always_selected_candidates - int((selection < self.n_always_selected_candidates).sum())
        if n_missing > 0:
            raise MCTuplesConstructionError(
                f"Size {self.size}, {self.name}: {n_missing} of the dummy rotational sibling tuple and the size "
                "below's base tuples are not selected."
            )
        new = selection[selection >= self.n_always_selected_candidates] - self.n_always_selected_candidates
        base_tuple_array = np.vstack([self.required_base_tuple_array, self.population.base_tuple_array[new]])
        try:
            self.size.check_lhs_lanes_and_tiles(tuple_array_of(base_tuple_array))
        except ValueError as error:
            raise MCTuplesConstructionError(f"Size {self.size}, {self.name}: {error}") from error
        return base_tuple_array


# ==================================================================================================
#  MCTuplesSolveSettings
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MCTuplesSolveSettings:
    """`MCTuplesSolveSettings` holds what every max-div solve of a construction shares.

    Attributes:
        n_workers: The number of max-div workers of each solve.
        seed: The seed of each max-div solve.
        rng: The random generator of the construction's own draws: the populations and the starting selections.
    """

    n_workers: int
    seed: int
    rng: np.random.Generator


# ==================================================================================================
#  MCTuplesSolveResult
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MCTuplesSolveResult:
    """`MCTuplesSolveResult` records 1 finished solve of a size, for the next solve, progress reports and inspection.

    Attributes:
        name: The solve's name, such as "cell selection".
        base_tuple_array: The size's base tuples after the solve, as a `(size / 4, 2)` array: the size below's base
            tuples first, then the new base tuples.
        solution: max-div's solution of the solve, with its score checkpoints and timeline.
    """

    name: str
    base_tuple_array: np.ndarray
    solution: ParallelMaxDivSolution

    @property
    def tuple_array(self) -> np.ndarray:
        """Return the size's tuples after the solve, with the size below's tuples first."""
        return tuple_array_of(self.base_tuple_array)

    @property
    def snake_case_name(self) -> str:
        """Return the solve's name as file names use it, such as `cell_selection`."""
        return self.name.replace(" ", "_")
