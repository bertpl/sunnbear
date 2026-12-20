"""This package holds the benchmark protocol: the rules that every solve of a benchmark run follows.

- `compute_xtol_range` and `max_fevals_for` derive a solve's tolerance range and evaluation budget
  from bisection's evaluation count, `n_bisection_fevals`, whose default in `run_benchmark` is
  `DEFAULT_N_BISECTION_FEVALS`; the budget is `MAX_FEVALS_FACTOR` times `n_bisection_fevals`;
- `max_benchmarkable_bound_to_width_ratio_for` returns the largest bound-to-width ratio
  ``max(abs(a), abs(b)) / (b - a)`` of an interval that `compute_xtol_range` accepts;
- `MCSolveSettings` maps the tuples of a Monte Carlo tuple set onto the `xtol` and the ``c`` of a test problem's
  solves, with ``c`` within the test problem's `CRange`, and gives those solves their evaluation budget;
- `compute_c_values_of_mc_tuples` returns a benchmark run's ``c`` for each tuple of the shipped tuple set, and
  `compute_c_of_mc_tuple` for 1 tuple, named by its index;
- `derive_seed` derives a seed per `SeedPurpose`, test problem and Monte Carlo sample from a root seed;
- `is_solution_correct` judges whether a solver's answer lies within `xtol` of a root.
"""

from .correctness import CORRECTNESS_CHECK_MAX_FEVALS, is_solution_correct
from .mc_solve_settings import MCSolveSettings
from .mc_tuple_c import compute_c_of_mc_tuple, compute_c_values_of_mc_tuples
from .seeds import SeedPurpose, derive_seed
from .tolerances import (
    DEFAULT_N_BISECTION_FEVALS,
    MAX_FEVALS_FACTOR,
    compute_xtol_range,
    max_benchmarkable_bound_to_width_ratio_for,
    max_fevals_for,
    validate_n_bisection_fevals,
)
