"""`generate_mc_tuples` constructs a nested set of (u, v) tuples that is symmetric under rotations by 90 degrees.

A size of `S` tuples consists of `S/4` base tuples in [0, 0.5]^2, each with its rotations by 90, 180 and 270 degrees
around (0.5, 0.5) (`rotations`), so every size's u values and v values are the same set, and every size's means are
0.5.

The construction builds the sizes bottom-up, the smallest first, and each larger size includes the size below it,
so every size is a prefix of the next. Every size holds exactly 1 tuple in each of its LHS lanes, along u and along v,
and exactly 1 in each of its tiles (`MCTuplesSize`).

`_build_size` builds each size in 3 max-div solves over base tuples, each implemented in the module of this package
named in parentheses, and each on the base tuples of the solve before it:

1. the cell selection picks the new base tuples from a population in the free cells of [0, 0.5]^2: the LHS cells where
   2 different free lanes cross, inside a free tile, where the free lanes and free tiles are those that the size below
   leaves free (`cell_selection`);
2. refinement 1 moves each new base tuple within its LHS cell of the size (`refinement`);
3. refinement 2 moves each new base tuple within a smaller square around it, inside the same LHS cell (`refinement`).

The 3 solves share:

- the max-div objective, the constraint that keeps the size below's base tuples, and the check of the size's tuples
  after the solve (`solve`);
- the distances between base tuples (`distances`);
- the rule for their iterations per worker (`iteration_budgets`).

The 3 solves draw their populations so that every value, and its mirror 1 - value, has an entropy of at least
`MIN_ENTROPY_BITS` (`population`).

`generate_mc_tuples_with_callback` passes each size's result, an `MCTuplesSizeResult`, to the caller's
`on_size_finished`, so that a long construction can show its progress and store its tuples and max-div's solutions as
it goes; `generate_mc_tuples` is the public entry point, without the callback.
"""

import time
from collections.abc import Callable

import numpy as np

from sunnbear._core.benchmark.mc_tuples.core import MCTuples, MCTuplesSize

from .cell_selection import MCTuplesCellSelectionSolve
from .construction_settings import (
    DEFAULT_N_REFINEMENT_CANDIDATES_PER_BASE_TUPLE,
    DEFAULT_N_WORKERS,
    DEFAULT_SEED,
    MCTuplesConstructionSettings,
)
from .refinement import MCTuplesRefinementSolve
from .size_result import MCTuplesSizeResult
from .solve import MCTuplesSolveSettings


# ==================================================================================================
#  generate_mc_tuples
# ==================================================================================================
def generate_mc_tuples(
    iteration_budget_factor: float,
    *,
    n_workers: int = DEFAULT_N_WORKERS,
    seed: int = DEFAULT_SEED,
    max_size: MCTuplesSize = MCTuplesSize.SIZE_1024,
    n_cell_selection_candidates_per_free_cell: int | None = None,
    n_refinement_candidates_per_base_tuple: int = DEFAULT_N_REFINEMENT_CANDIDATES_PER_BASE_TUPLE,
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

    Each size's new base tuples come from 3 max-div solves:

    - the cell selection picks them from a random population with `n_cell_selection_candidates_per_free_cell`
      candidate base tuples in each free cell of the size; an LHS cell is the crossing of 2 LHS lanes of the size,
      and a free cell is an LHS cell that the cell selection can pick;
    - refinement 1 moves each new base tuple within its LHS cell of the size: for each new base tuple, it picks 1
      among that base tuple itself and `n_refinement_candidates_per_base_tuple` random candidates that are spread
      evenly over that cell;
    - refinement 2 does the same in a smaller square around the base tuple that refinement 1 picked, inside the same
      LHS cell.

    A new base tuple never leaves its LHS cell of the size, so it keeps that size's LHS lanes and tile.

    The 3 solves maximize the geomean of 3 values of gpq(0.1), the geometric pseudo-quantile at level 0.1, a soft
    minimum that `MCTuplesStats` reports: one over each tuple's distance to its nearest other tuple along u, one along v
    and one in squared L2.

    Along each axis, a base tuple holds 2 values, its u and its v, but max-div gives each candidate only 1
    nearest-neighbor distance per metric, so the solves count the smaller of the 2 values' nearest-neighbor distances.

    Every distance is measured cyclically: each axis is a circle on which 0 and 1 meet, so a value near 0 and a value
    near 1 count as close.

    Each solve runs `n_workers` max-div workers, and `MCTuplesIterationBudgets` sets the iterations of each worker from
    `iteration_budget_factor`.

    A factor of 1 takes about 1 h of wall-clock time on a machine with 16 cores when every other argument keeps its
    default, and the time grows in proportion to the factor.

    A rerun with the same arguments gives the same set on the same machine, with the same versions of sunnbear and its
    dependencies, because the budgets count iterations, not time.

    Args:
        iteration_budget_factor: The factor on every solve's iterations per worker, above 0.
        n_workers: The number of max-div workers per solve; more workers search from more seeds, and may exceed the
            number of cores. The set depends on the number of workers, so a rerun that should give the same set passes
            the same count.
        seed: The seed of every random draw and of every max-div solve.
        max_size: The largest size to build, 1 of `MCTuplesSize`; every size up to it is built, however small
            `iteration_budget_factor` is, so a short run that wants fewer sizes passes a smaller `max_size`.
        n_cell_selection_candidates_per_free_cell: The number of candidate base tuples that the cell selection draws
            in each free cell of a size, at least 1, the same at every size; None, the default, gives the largest size
            1 candidate per free cell and a smaller size more
            (`MCTuplesCellSelectionSolve.default_n_candidates_per_free_cell`).
        n_refinement_candidates_per_base_tuple: The number of random candidate base tuples that each refinement
            draws around each new base tuple, spread evenly over the base tuple's LHS cell in refinement 1 and over the
            smaller square in refinement 2; at least 1.

    Raises:
        ValueError: If any of these holds:

            - `iteration_budget_factor` is not above 0;
            - `n_workers`, `n_cell_selection_candidates_per_free_cell` or `n_refinement_candidates_per_base_tuple` is
              below 1;
            - `max_size` is not 1 of `MCTuplesSize`.
        MCTuplesConstructionError: If a size cannot be built within its constraints, which can happen when
            `iteration_budget_factor` is too small for max-div to meet them.
    """
    construction_settings = MCTuplesConstructionSettings(
        iteration_budget_factor=iteration_budget_factor,
        n_workers=n_workers,
        seed=seed,
        max_size=max_size,
        n_cell_selection_candidates_per_free_cell=n_cell_selection_candidates_per_free_cell,
        n_refinement_candidates_per_base_tuple=n_refinement_candidates_per_base_tuple,
    )
    return generate_mc_tuples_with_callback(construction_settings)


# ==================================================================================================
#  generate_mc_tuples_with_callback
# ==================================================================================================
def generate_mc_tuples_with_callback(
    construction_settings: MCTuplesConstructionSettings,
    *,
    on_size_finished: Callable[[MCTuplesSizeResult], None] | None = None,
) -> MCTuples:
    """Construct the nested set of `construction_settings` size by size, and report each size to `on_size_finished`.

    `generate_mc_tuples` documents the construction; this function also passes each size's `MCTuplesSizeResult` to
    `on_size_finished` as soon as the size is built; an `on_size_finished` of None reports nothing.
    `generate_mc_tuples_with_callback` stays out of the public API, which would otherwise have to expose
    `MCTuplesSizeResult` and `MCTuplesSolveResult`.

    Raises:
        MCTuplesConstructionError: If a size cannot be built within its constraints, which can happen when
            `construction_settings.iteration_budget_factor` is too small for max-div to meet them.
    """
    solve_settings = construction_settings.new_solve_settings()
    result: MCTuplesSizeResult | None = None
    for size in MCTuplesSize.up_to(construction_settings.max_size):
        result = _build_size(size, result, construction_settings, solve_settings)
        if on_size_finished is not None:
            on_size_finished(result)
    assert result is not None  # noqa: S101 -- MCTuplesSize.up_to never returns an empty tuple
    return result.tuples


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _build_size(
    size: MCTuplesSize,
    size_below_result: MCTuplesSizeResult | None,
    construction_settings: MCTuplesConstructionSettings,
    solve_settings: MCTuplesSolveSettings,
) -> MCTuplesSizeResult:
    """Build `size` on `size_below_result`, None for the smallest size, and return the result of `size`.

    The size's solves run in order, each on the result of the solve before it: the cell selection, then 1 refinement per
    width of `construction_settings.refinement_square_widths_in_lanes`, named by its place in that order.
    """
    t_start = time.perf_counter()
    if size_below_result is not None:
        required_base_tuple_array = size_below_result.base_tuple_array
    else:
        required_base_tuple_array = np.zeros((0, 2))
    iteration_budgets = construction_settings.iteration_budgets

    # --- cell selection -------------------------
    solve_results = [
        MCTuplesCellSelectionSolve(
            n_candidates_per_free_cell=construction_settings.n_cell_selection_candidates_per_free_cell,
            required_base_tuple_array=required_base_tuple_array,
            size=size,
            solve_settings=solve_settings,
            iteration_budgets=iteration_budgets,
        ).run()
    ]

    # --- refinements ----------------------------
    for i, square_width_in_lanes in enumerate(construction_settings.refinement_square_widths_in_lanes, start=1):
        refinement = MCTuplesRefinementSolve(
            name=f"refinement {i}",
            n_candidates_per_base_tuple=construction_settings.n_refinement_candidates_per_base_tuple,
            square_width_in_lanes=square_width_in_lanes,
            previous_solve_result=solve_results[-1],
            size=size,
            solve_settings=solve_settings,
            iteration_budgets=iteration_budgets,
        )
        solve_results.append(refinement.run())

    return MCTuplesSizeResult(size=size, t_wall_sec=time.perf_counter() - t_start, solve_results=tuple(solve_results))
