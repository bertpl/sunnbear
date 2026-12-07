"""This package constructs the nested tuple set, in which each size includes the size below it.

The `generate` module documents the construction and names the module that implements each of its steps;
``MC_TUPLE_CONSTRUCTION.md``, in the package `sunnbear._core.benchmark.mc_tuples`, states the rules that span these
modules.
"""

from .construction_settings import (
    DEFAULT_N_REFINEMENT_CANDIDATES_PER_BASE_TUPLE,
    DEFAULT_N_WORKERS,
    DEFAULT_SEED,
    MCTuplesConstructionSettings,
)
from .exceptions import MCTuplesConstructionError
from .generate import generate_mc_tuples, generate_mc_tuples_with_callback
from .iteration_budgets import MCTuplesIterationBudgets
from .population import MIN_ENTROPY_BITS
from .size_result import MCTuplesSizeResult
from .solve import MCTuplesSolveResult
