"""This package constructs the nested tuple set, in which each size includes the size below it.

The `generate` module documents the construction and names the module that implements each of its steps.
"""

from .construction_settings import (
    DEFAULT_N_POPULATION,
    DEFAULT_N_REFINEMENT_RANDOM_CANDIDATES_PER_CELL,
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
