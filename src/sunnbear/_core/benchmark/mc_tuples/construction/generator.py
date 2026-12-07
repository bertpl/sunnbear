"""`generate_mc_tuples` constructs a nested set of (u, v) tuples that is symmetric under rotations by 90 degrees.

A size of `S` tuples consists of `S/4` base tuples in [0, 0.5]^2, each with its rotations by 90, 180 and 270 degrees
around (0.5, 0.5) (`rotations`), so every size's u values and v values are the same set, and every size's means are
0.5.

The construction builds the sizes bottom-up, the smallest first, and each larger size includes the size below it,
so every size is a prefix of the next. Every size holds exactly 1 tuple in each of its LHS lanes, along u and along v,
and exactly 1 in each of its tiles (`MCTuplesSize`).

`MCTuplesGenerator` builds each size in 2 max-div solves over base tuples, each implemented in the module of this
package named in parentheses:

1. the selection solve picks the new base tuples from a population over the LHS lanes and tiles of [0, 0.5]^2 that
   the size below leaves free (`selection`);
2. the refinement solve moves each new base tuple within its LHS cell of the largest size (`refinement`).

Both solves share:

- the max-div objective and the constraint that keeps the size below's base tuples (`solve`);
- the distances between base tuples (`distances`).

Both solves draw their populations so that every value, and its mirror 1 - value, has an entropy of at least
`MIN_ENTROPY_BITS` (`population`).

`MCTuplesGenerator` passes each size's result, an `MCTuplesSizeResult`, to the caller's `on_size_finished`, so that a
long construction can show its progress and store its tuples and max-div's solutions as it goes.
"""

import time
from collections.abc import Callable

import numpy as np

from sunnbear._core.benchmark.mc_tuples.core import MCTuples, MCTuplesSize

from .refinement import MCTuplesRefinementSolve
from .selection import MCTuplesSelectionSolve
from .size_result import MCTuplesSizeResult
from .solve import MCTuplesSolveSettings

# `generate_mc_tuples`, `MCTuplesGenerator` and `scripts/generate_mc_tuples.py` take their argument defaults from these
# constants, so that the 3 cannot drift apart; `generate_mc_tuples` documents each argument.
DEFAULT_N_WORKERS = 32
DEFAULT_SEED = 42
# The default population is the number of LHS cells where 2 free lanes of the largest size cross, so that size's
# selection solve gets exactly 1 candidate in each LHS cell that it can pick.
#
# At every smaller size, the number of LHS cells where 2 of that size's free lanes cross divides the population
# exactly, so `draw_in_off_diagonal_cells` gives each of those LHS cells the same number of candidates.
#
# A max-div iteration takes time in proportion to the population. More candidates per LHS cell would only add a choice
# of positions inside a cell, which the refinement solve makes anyway, and fewer would leave LHS cells that the
# selection solve cannot pick.
DEFAULT_N_POPULATION = max(MCTuplesSize).n_free_lower_half_lhs_lanes ** 2
DEFAULT_N_REFINEMENT_RANDOM_CANDIDATES_PER_CELL = 256


# ==================================================================================================
#  MCTuplesGenerator
# ==================================================================================================
class MCTuplesGenerator:
    """`MCTuplesGenerator` builds the nested tuple set size by size, 2 max-div solves per size, and reports every size.

    Each attribute except `on_size_finished` holds the `generate_mc_tuples` argument of the same name, which
    `generate_mc_tuples` documents.

    Attributes:
        on_size_finished: Called with each size's `MCTuplesSizeResult` as soon as the size is built; None reports
            nothing.
    """

    def __init__(
        self,
        *,
        n_workers: int = DEFAULT_N_WORKERS,
        seed: int = DEFAULT_SEED,
        n_population: int = DEFAULT_N_POPULATION,
        n_refinement_random_candidates_per_cell: int = DEFAULT_N_REFINEMENT_RANDOM_CANDIDATES_PER_CELL,
        on_size_finished: Callable[[MCTuplesSizeResult], None] | None = None,
    ) -> None:
        """Set the settings of every construction of this generator.

        Raises:
            ValueError: If `n_workers`, `n_population` or `n_refinement_random_candidates_per_cell` is below 1.
        """
        if n_workers < 1:
            raise ValueError(f"n_workers must be at least 1 (got {n_workers}).")
        if n_population < 1:
            raise ValueError(f"n_population must be at least 1 (got {n_population}).")
        if n_refinement_random_candidates_per_cell < 1:
            raise ValueError(
                "n_refinement_random_candidates_per_cell must be at least 1 "
                f"(got {n_refinement_random_candidates_per_cell})."
            )
        self.n_workers = n_workers
        self.seed = seed
        self.n_population = n_population
        self.n_refinement_random_candidates_per_cell = n_refinement_random_candidates_per_cell
        self.on_size_finished = on_size_finished

    # --------------------------------------------------------------------------
    #  Main API
    # --------------------------------------------------------------------------
    def generate(self, iteration_budget_factor: float, max_size: MCTuplesSize = MCTuplesSize.SIZE_1024) -> MCTuples:
        """Construct the nested set up to `max_size`; size `k` is its first `k` tuples.

        An `iteration_budget_factor` of 1 takes about 30 min on a machine with 16 cores at the default
        `n_workers` and `n_population`; `generate_mc_tuples`, which runs this method, documents how the factor sets
        each solve's iterations.

        Args:
            iteration_budget_factor: The factor on every max-div solve's iterations per worker, above 0.
            max_size: The largest size to build, 1 of `MCTuplesSize`; every size up to it is built, however small
                `iteration_budget_factor` is.

        Raises:
            ValueError: If `iteration_budget_factor` is not above 0, or `max_size` is not 1 of `MCTuplesSize`.
            MCTuplesConstructionError: If a size cannot be built within its constraints, which can happen when
                `iteration_budget_factor` is too small for max-div to meet them.
        """
        settings = MCTuplesSolveSettings(
            n_workers=self.n_workers,
            iteration_budget_factor=iteration_budget_factor,
            seed=self.seed,
            rng=np.random.default_rng(self.seed),
        )
        result: MCTuplesSizeResult | None = None
        for size in MCTuplesSize.up_to(max_size):
            result = self._build_size(size, result, settings)
            if self.on_size_finished is not None:
                self.on_size_finished(result)
        assert result is not None  # noqa: S101 -- MCTuplesSize.up_to never returns an empty tuple
        return result.tuples

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _build_size(
        self,
        size: MCTuplesSize,
        size_below_result: MCTuplesSizeResult | None,
        settings: MCTuplesSolveSettings,
    ) -> MCTuplesSizeResult:
        """Build `size` on `size_below_result`, None for the smallest size, and return the result of `size`."""
        t_start = time.perf_counter()
        if size_below_result is not None:
            required_base_tuple_array = size_below_result.refined_base_tuple_array
        else:
            required_base_tuple_array = np.zeros((0, 2))

        # --- selection --------------------------
        selection_solve = MCTuplesSelectionSolve(self.n_population, required_base_tuple_array, size, settings)
        selected_base_tuple_array, selection_solution = selection_solve.run()

        # --- refinement -------------------------
        refinement_solve = MCTuplesRefinementSolve(
            self.n_refinement_random_candidates_per_cell, selected_base_tuple_array, size, settings
        )
        refined_base_tuple_array, refinement_solution = refinement_solve.run()

        return MCTuplesSizeResult(
            size=size,
            t_wall_sec=time.perf_counter() - t_start,
            selected_base_tuple_array=selected_base_tuple_array,
            refined_base_tuple_array=refined_base_tuple_array,
            selection_solution=selection_solution,
            refinement_solution=refinement_solution,
        )


# ==================================================================================================
#  generate_mc_tuples
# ==================================================================================================
def generate_mc_tuples(
    iteration_budget_factor: float,
    *,
    n_workers: int = DEFAULT_N_WORKERS,
    seed: int = DEFAULT_SEED,
    max_size: MCTuplesSize = MCTuplesSize.SIZE_1024,
    n_population: int = DEFAULT_N_POPULATION,
    n_refinement_random_candidates_per_cell: int = DEFAULT_N_REFINEMENT_RANDOM_CANDIDATES_PER_CELL,
) -> MCTuples:
    """Construct a nested Monte Carlo (u, v) tuple set up to `max_size`, with max-div's iterations scaled by a factor.

    Size `k` of the set is its first `k` tuples. Each size consists of base tuples in [0, 0.5]^2, each followed by its
    rotations by 90, 180 and 270 degrees around (0.5, 0.5), which map (u, v) to (1 - v, u), (1 - u, 1 - v) and
    (v, 1 - u).

    So every size's u values and v values are the same set, symmetric around 0.5, and every size's mean u
    and mean v are exactly 0.5.

    Every size of `n` tuples holds exactly 1 tuple in each of its `n` LHS lanes, the equal parts of width `1/n` along
    u and along v, and exactly 1 tuple in each of its tiles, the squares of a `sqrt(n)` by `sqrt(n)` grid
    (`MCTuplesSize`).

    Each size's new base tuples come from 2 max-div solves:

    - the selection solve picks them from a random population of about `n_population` candidate base tuples;
    - the refinement solve moves each new base tuple within its LHS cell of the largest size, the crossing of 2 LHS
      lanes of that size: it picks 1 base tuple per such cell among the base tuple itself and
      `n_refinement_random_candidates_per_cell` random candidates that are spread evenly over that cell.

    Both solves maximize the geomean of 3 values of gpq(0.1), the geometric pseudo-quantile at level 0.1, a soft
    minimum that `MCTuplesStats` reports: one over each tuple's distance to its nearest other tuple along u, one along v
    and one in squared L2.

    Along each axis, a base tuple holds 2 values, its u and its v, but max-div gives each candidate only 1
    nearest-neighbor distance per metric, so the solves count the smaller of the 2 values' nearest-neighbor distances.

    Every distance is measured cyclically: each axis is a circle on which 0 and 1 meet, so a value near 0 and a value
    near 1 count as close.

    Each solve runs `n_workers` max-div workers, and each worker runs `iteration_budget_factor * n` iterations, where
    `n` is:

    - for the selection solve, `1000 + 20 * size`;
    - for the refinement solve, `10000` at every size.

    A factor of 1 takes about 30 min of wall-clock time on a machine with 16 cores at the default `n_workers` and
    `n_population`, and the time grows in proportion to the factor. A rerun with the same arguments gives the same set
    on any machine, because the budgets count iterations, not time.

    Args:
        iteration_budget_factor: The factor on every solve's iterations per worker, above 0.
        n_workers: The number of max-div workers per solve; more workers search from more seeds, and may exceed the
            number of cores. The set depends on it, so a rerun that should give the same set passes the same count.
        seed: The seed of every random draw and of every max-div solve.
        max_size: The largest size to build, 1 of `MCTuplesSize`; every size up to it is built, however small
            `iteration_budget_factor` is, so a short run that wants fewer sizes passes a smaller `max_size`.
        n_population: The number of candidate base tuples drawn for each size's selection solve, at least 1; the
            candidates in a diagonal LHS cell, whose u and v share an LHS lane, and those in a tile that the size
            below's base tuples fill are dropped. max-div starts from 1 candidate in each tile that the size below
            leaves empty; where the LHS cell chosen for that candidate holds none, a new candidate is drawn in it. The
            default gives the largest size's selection solve exactly 1 candidate in each LHS cell that this solve can
            pick.
        n_refinement_random_candidates_per_cell: The number of random candidate base tuples that the refinement solve
            draws in each new base tuple's LHS cell of the largest size, spread evenly over that cell; at least 1.

    Raises:
        ValueError: If any of these holds:

            - `iteration_budget_factor` is not above 0;
            - `n_workers`, `n_population` or `n_refinement_random_candidates_per_cell` is below 1;
            - `max_size` is not 1 of `MCTuplesSize`.
        MCTuplesConstructionError: If a size cannot be built within its constraints, which can happen when
            `iteration_budget_factor` is too small for max-div to meet them.
    """
    generator = MCTuplesGenerator(
        n_workers=n_workers,
        seed=seed,
        n_population=n_population,
        n_refinement_random_candidates_per_cell=n_refinement_random_candidates_per_cell,
    )
    return generator.generate(iteration_budget_factor, max_size)
