"""`MCSolveSettings` maps each tuple's u log-uniformly onto the `xtol` range and its v linearly onto the c-range, and
gives every solve the evaluation budget of `max_fevals_for`."""

import numpy as np
import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuples, MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.protocol import (
    DEFAULT_N_BISECTION_FEVALS,
    MCSolveSettings,
    compute_xtol_range,
    max_fevals_for,
)
from sunnbear._core.problems.core import CRange, FormulaRegistry


def test_the_settings_map_u_log_uniformly_onto_the_xtol_range_and_v_linearly_onto_the_c_range():
    """u = 0.5 maps to the geometric mean of the bounds of the `xtol` range, v sets c linearly within the c-range,
    and every solve gets the evaluation budget of `max_fevals_for`."""
    # --- arrange ----------------------
    mc_tuples = MCTuples([0.5, 0.25], [0.5, 0.25])
    xtol_min, xtol_max = compute_xtol_range(a=-1.0, b=3.0, n_bisection_fevals=5)

    # --- act --------------------------
    mc_solve_settings = MCSolveSettings(
        a=-1.0, b=3.0, n_bisection_fevals=5, c_range=CRange(c_min=-2.0, c_max=2.0), mc_tuples=mc_tuples
    )

    # --- assert -----------------------
    assert mc_solve_settings.xtols == pytest.approx(
        [np.sqrt(xtol_min * xtol_max), xtol_min * (xtol_max / xtol_min) ** 0.25]
    )
    assert mc_solve_settings.cs == pytest.approx([0.0, -1.0])
    assert mc_solve_settings.max_fevals == max_fevals_for(n_bisection_fevals=5)


def test_the_settings_of_a_test_problem_take_its_interval_and_its_c_range():
    """`from_test_problem` takes the interval bounds and the c-range from the calibrated test problem."""
    # --- arrange ----------------------
    problem = FormulaRegistry.candidate_from_id("f99.801[p1=0.2]").calibrated(CRange(c_min=-1.0, c_max=0.5))
    mc_tuples = MCTuples([0.5, 0.25], [0.5, 0.25])

    # --- act --------------------------
    mc_solve_settings = MCSolveSettings.from_test_problem(problem, n_bisection_fevals=40, mc_tuples=mc_tuples)

    # --- assert -----------------------
    assert (mc_solve_settings.a, mc_solve_settings.b) == (problem.a, problem.b)
    assert mc_solve_settings.c_range == CRange(c_min=-1.0, c_max=0.5)
    assert mc_solve_settings.n_bisection_fevals == 40
    assert mc_solve_settings.mc_tuples is mc_tuples


def test_the_default_settings_of_a_test_problem_take_the_default_bisection_count_and_the_largest_shipped_tuples():
    """`from_test_problem_over_shipped_tuples` sets `DEFAULT_N_BISECTION_FEVALS` and the tuples of the largest shipped
    size."""
    # --- arrange ----------------------
    problem = FormulaRegistry.candidate_from_id("f99.801[p1=0.2]").calibrated(CRange(c_min=-1.0, c_max=0.5))

    # --- act --------------------------
    mc_solve_settings = MCSolveSettings.from_test_problem_over_shipped_tuples(problem)

    # --- assert -----------------------
    assert mc_solve_settings.n_bisection_fevals == DEFAULT_N_BISECTION_FEVALS
    np.testing.assert_array_equal(mc_solve_settings.mc_tuples.u, load_mc_tuples(max(MCTuplesSize)).u)
    np.testing.assert_array_equal(mc_solve_settings.mc_tuples.v, load_mc_tuples(max(MCTuplesSize)).v)
