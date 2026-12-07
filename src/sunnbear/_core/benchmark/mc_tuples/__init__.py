"""This package holds the Monte Carlo (MC) tuple set: the class, its construction, and the shipped artifact.

The MC tuples are the (u, v) tuples that every Monte Carlo benchmark run samples from. ``MC_TUPLE_CONSTRUCTION.md``
beside this file states what the set must satisfy, what each solve of the construction may change, and how the shipped
set is built.

- `MCTuples` holds a set of tuples, maps them onto a test problem, reports their spread as `MCTuplesStats`, and
  reports the entropy of their values as `MCTuplesEntropyStats`;
- `MCTuplesSize` lists the set's sizes and divides the unit square into LHS lanes and tiles for each size;
  `MIN_ENTROPY_BITS` is the lowest entropy, in bits, that `generate_mc_tuples` leaves in any value;
- `generate_mc_tuples` constructs a nested set that is symmetric under rotations by 90 degrees around (0.5, 0.5), so
  every size's means are 0.5 on both axes, and every size holds exactly 1 tuple in each of its LHS lanes and tiles. It
  runs 3 max-div solves per size (`construction`); `generate_mc_tuples_with_callback` runs the same construction from
  an `MCTuplesConstructionSettings`, and reports each size's `MCTuplesSizeResult`, which holds an
  `MCTuplesSolveResult` per solve;
- `generate_mc_tuples` raises `MCTuplesConstructionError` when a size cannot meet its constraints;
- the `DEFAULT_*` constants hold the defaults of the arguments of `generate_mc_tuples`;
- `load_mc_tuples(size)` returns one size of the shipped set, 1 of `MCTuplesSize`; `MCTuplesDeclaration`
  declares the set as the data artifact `mc_tuples`.
"""

from .artifact import MCTuplesDeclaration, load_mc_tuples
from .construction import (
    DEFAULT_N_REFINEMENT_CANDIDATES_PER_BASE_TUPLE,
    DEFAULT_N_WORKERS,
    DEFAULT_SEED,
    MIN_ENTROPY_BITS,
    MCTuplesConstructionError,
    MCTuplesConstructionSettings,
    MCTuplesSizeResult,
    MCTuplesSolveResult,
    generate_mc_tuples,
    generate_mc_tuples_with_callback,
)
from .core import MCTuples, MCTuplesEntropyStats, MCTuplesSize, MCTuplesStats
