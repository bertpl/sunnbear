"""`ParamTupleSubsetSelector` picks combinations that are spread evenly over a pool and along each parameter."""

import numpy as np
import pytest

from sunnbear._core.problems.core import ParamAxis, ParamCoupledGrid, ParamTable
from sunnbear._core.problems.core.param_tuple_building import (
    ParamTuplePool,
    ParamTupleSubsetProblem,
    ParamTupleSubsetSelector,
)

from .helpers import accept_a_below_5, accept_all, build_grid, build_pool


def _selector(pool: ParamTuplePool, *, n_tuples: int) -> ParamTupleSubsetSelector:
    """Return a selector that picks `n_tuples` combinations from `pool`."""
    return ParamTupleSubsetSelector(
        problem=ParamTupleSubsetProblem(pool=pool, n_tuples=n_tuples), n_iterations_per_tuple=10
    )


def _geomean_separation(positions: np.ndarray) -> float:
    """Return the geometric mean of the distance from each position to the nearest other one."""
    distances = np.sqrt(((positions[:, np.newaxis] - positions[np.newaxis]) ** 2).sum(axis=-1))
    np.fill_diagonal(distances, np.inf)
    return float(np.exp(np.log(distances.min(axis=1)).mean()))


# The sweep gives `a` and `b` 30 and 11 values, in 40 combinations.
_COUPLED_GRID = ParamCoupledGrid(axes=(ParamAxis("a", 0.0, 29.0, 1.0), ParamAxis("b", 0.0, 10.0, 1.0)), n_tuples=15)
_TABLE = ParamTable(names=("a", "b"), rows=tuple((float(i % 7), float(i**2)) for i in range(20)), n_tuples=8)
_RECIPES_WITH_CHECKS = [
    pytest.param(build_grid(30, 20, n_tuples=80), accept_all, id="2_axes"),
    pytest.param(build_grid(12, 3, 9, n_tuples=50), accept_all, id="an_axis_of_3_values"),
    pytest.param(build_grid(50, 40, 30, n_tuples=100), accept_all, id="large_grid"),
    pytest.param(build_grid(100, 4, n_tuples=60), accept_all, id="an_axis_longer_than_the_subset"),
    pytest.param(build_grid(12, 20, n_tuples=40), accept_a_below_5, id="a_grid_with_invalid_combinations"),
    pytest.param(_COUPLED_GRID, accept_all, id="coupled_grid"),
    pytest.param(_TABLE, accept_all, id="table"),
]


# ==================================================================================================
#  The picked combinations
# ==================================================================================================
@pytest.mark.only_with_numba_jit
@pytest.mark.parametrize("recipe, check_validity", _RECIPES_WITH_CHECKS)
def test_the_picked_combinations_meet_every_constraint(recipe, check_validity):
    """The picked combinations are `n_tuples` different ones of the pool, in ascending order, and each constraint of the
    problem holds."""
    # --- arrange ----------------------
    pool = build_pool(recipe, check_validity)
    selector = _selector(pool, n_tuples=recipe.n_tuples)

    # --- act --------------------------
    combination_indices = selector.select_combination_indices()

    # --- assert -----------------------
    assert sorted(set(combination_indices)) == list(combination_indices)
    assert len(combination_indices) == recipe.n_tuples
    picked_rows = set(np.flatnonzero(np.isin(pool.combination_indices, combination_indices)).tolist())
    assert len(picked_rows) == recipe.n_tuples
    for constraint in selector.problem.constraints():
        assert len(picked_rows & constraint.int_set) >= constraint.min_count


@pytest.mark.only_with_numba_jit
@pytest.mark.parametrize("recipe, check_validity", _RECIPES_WITH_CHECKS)
def test_the_picked_combinations_are_spread_more_evenly_than_random_ones(recipe, check_validity):
    """The geometric mean of the distances to the nearest other combination is larger than in each of 20 random subsets.
    Along each parameter, the number of tuples in a range of values can differ from the number that an even spread
    gives. The largest such difference is at most the median of that of the random subsets."""
    # --- arrange ----------------------
    pool = build_pool(recipe, check_validity)
    n_tuples = recipe.n_tuples
    positions = pool.compute_positions()
    rng = np.random.default_rng(1)
    random_subsets = [rng.choice(len(pool), n_tuples, replace=False) for _ in range(20)]

    def largest_deviations(rows: np.ndarray) -> np.ndarray:
        """Return, per parameter, the largest deviation from an even spread in the number of tuples in any range."""
        deviations = []
        for i_param in range(pool.ranks.shape[1]):
            share_per_rank = pool.compute_share_per_rank(i_param)
            counts = np.bincount(pool.ranks[rows, i_param], minlength=len(share_per_rank))
            deviations.append(np.ptp(np.concatenate([[0.0], np.cumsum(counts - n_tuples * share_per_rank)])))
        return np.array(deviations)

    # --- act --------------------------
    combination_indices = _selector(pool, n_tuples=n_tuples).select_combination_indices()

    # --- assert -----------------------
    rows = np.flatnonzero(np.isin(pool.combination_indices, combination_indices))
    assert _geomean_separation(positions[rows]) > max(_geomean_separation(positions[s]) for s in random_subsets)
    median_deviations = np.median([largest_deviations(subset) for subset in random_subsets], axis=0)
    assert (largest_deviations(rows) <= median_deviations).all()


@pytest.mark.only_with_numba_jit
@pytest.mark.parametrize("recipe, check_validity", _RECIPES_WITH_CHECKS)
def test_a_second_solve_picks_the_same_combinations(recipe, check_validity):
    """Solving equal problems twice gives the same result."""
    # --- arrange ----------------------
    selectors = [_selector(build_pool(recipe, check_validity), n_tuples=recipe.n_tuples) for _ in range(2)]

    # --- act / assert -----------------
    assert selectors[0].select_combination_indices() == selectors[1].select_combination_indices()


def test_a_pool_with_exactly_n_tuples_is_returned_without_a_solve(monkeypatch):
    """All combinations of the pool are returned, and max-div doesn't run."""
    # --- arrange ----------------------
    pool = build_pool(build_grid(12, 4, n_tuples=20), accept_a_below_5)
    monkeypatch.setattr(ParamTupleSubsetSelector, "_solve_max_div_problem", lambda _self: pytest.fail("max-div ran"))

    # --- act / assert -----------------
    assert _selector(pool, n_tuples=20).select_combination_indices() == tuple(pool.combination_indices.tolist())
