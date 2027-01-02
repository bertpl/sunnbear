"""`ParamTuplePool` holds valid combinations of a recipe, spread evenly over all of them, and their ranks."""

import re

import numpy as np
import pytest

from sunnbear._core.problems.core import ParamAxis, ParamCoupledGrid, ParamNotation, ParamProductGrid, ParamTable
from sunnbear._core.problems.core.param_tuple_building import ParamTuplePool, ParamTuplePoolSettings

from .helpers import accept_a_below_5, accept_all, build_grid, build_pool

_SMALL_SETTINGS = ParamTuplePoolSettings(target_pool_size=50, max_visited_combinations=200, n_compared_walks=8)


# ==================================================================================================
#  The combinations of a pool
# ==================================================================================================
@pytest.mark.parametrize(
    "recipe",
    [
        build_grid(10, 8, n_tuples=10),
        ParamCoupledGrid(axes=(ParamAxis("a", 0.0, 9.0, 1.0), ParamAxis("b", 0.0, 4.0, 1.0)), n_tuples=5),
        ParamTable(names=("a", "b"), rows=((7.0, 1.0), (1.0, 2.0), (0.0, 3.0), (4.0, 1.0), (2.0, 2.0)), n_tuples=4),
    ],
)
def test_the_pool_of_a_small_recipe_holds_all_its_valid_combinations(recipe):
    """A recipe of any kind is visited as a whole, and its combinations come in ascending order."""
    # --- act --------------------------
    pool = build_pool(recipe, accept_a_below_5)

    # --- assert -----------------------
    valid_indices = [index for index, (a, _) in enumerate(recipe.combinations()) if a < 5.0]
    assert pool.combination_indices.tolist() == valid_indices
    assert len(pool) == len(valid_indices)


def test_the_pool_of_a_large_recipe_covers_each_pair_of_parameters_evenly():
    """A pool of 10,000 of 1,000,000 combinations has, for each pair of parameters, about the same number of
    combinations in each of 10 x 10 blocks of neighboring values. A 4th parameter with 1 value changes nothing."""
    # --- act --------------------------
    pool = build_pool(build_grid(100, 100, 100, 1, n_tuples=20))

    # --- assert -----------------------
    assert len(pool) == 10_000
    blocks = pool.ranks // 10
    for i, j in ((0, 1), (0, 2), (1, 2)):
        counts = np.bincount(blocks[:, i] * 10 + blocks[:, j], minlength=100)
        assert counts.min() >= 80
        assert counts.max() <= 120


@pytest.mark.parametrize("n_tuples, expected_size", [(20, 50), (60, 60)])
def test_the_walk_stops_at_the_target_size_or_at_n_tuples(n_tuples, expected_size):
    """A pool has the target size, and a larger `n_tuples` makes it grow."""
    # --- act --------------------------
    pool = ParamTuplePool.from_recipe(
        build_grid(30, 30, n_tuples=n_tuples), check_validity=accept_all, settings=_SMALL_SETTINGS
    )

    # --- assert -----------------------
    assert len(pool) == expected_size


def test_the_walk_stops_at_the_maximum_number_of_visited_combinations():
    """If too few combinations are valid to reach the target size, the pool holds all valid ones that were visited."""
    # --- arrange ----------------------
    settings = ParamTuplePoolSettings(target_pool_size=100, max_visited_combinations=120, n_compared_walks=8)

    # --- act --------------------------
    pool = ParamTuplePool.from_recipe(
        build_grid(30, 30, n_tuples=10), check_validity=accept_a_below_5, settings=settings
    )

    # --- assert -----------------------
    assert 15 <= len(pool) <= 25  # of the 120 visited combinations, 1/6 are valid


@pytest.mark.parametrize(
    "recipe, message",
    [
        (
            build_grid(10, 5, n_tuples=30),
            "The recipe asks for n_tuples=30, but only 25 of its 50 combinations are valid.",
        ),
        (
            build_grid(1000, 1000, n_tuples=40),
            "The recipe asks for n_tuples=40, but only 1 valid combinations were found among 200 of its 1_000_000.",
        ),
    ],
)
def test_too_few_valid_combinations_raise(recipe, message):
    """The error gives the numbers of valid and of visited combinations, and says whether all were visited."""
    with pytest.raises(ValueError, match=re.escape(message)):
        ParamTuplePool.from_recipe(recipe, check_validity=accept_a_below_5, settings=_SMALL_SETTINGS)


def test_a_recipe_without_n_tuples_has_no_pool():
    """Building a pool for a recipe without an `n_tuples` raises a `ValueError`."""
    with pytest.raises(ValueError, match="needs a pool"):
        build_pool(ParamProductGrid(axes=(ParamAxis("a", 0.0, 1.0, 1.0),)))


# ==================================================================================================
#  The values that a pool derives from its combinations
# ==================================================================================================
def test_ranks_positions_and_shares():
    """The ranks, positions and shares leave out a parameter with 1 value in the pool, and the positions are scaled to
    the values in the pool."""
    # --- arrange ----------------------
    table = ParamTable(
        names=("a", "b", "c"),
        # the row with a = 9 is rejected, so 1 is the only value of b in the pool, and 8 the highest value of c
        rows=(
            (1.0, 1.0, 8.0),
            (4.0, 1.0, 4.0),
            (2.0, 1.0, 2.0),
            (1.0, 1.0, 2.0),
            (4.0, 1.0, 8.0),
            (9.0, 3.0, 16.0),
            (2.0, 1.0, 8.0),
        ),
        n_tuples=6,
    )

    # --- act --------------------------
    pool = build_pool(table, accept_a_below_5)

    # --- assert -----------------------
    assert pool.ranks.tolist() == [[0, 2], [2, 1], [1, 0], [0, 0], [2, 2], [1, 2]]
    assert pool.compute_positions().tolist() == [[0.0, 1.0], [1.0, 0.5], [0.5, 0.0], [0.0, 0.0], [1.0, 1.0], [0.5, 1.0]]
    assert pool.compute_share_per_rank(0).tolist() == pytest.approx([2 / 6, 2 / 6, 2 / 6])
    assert pool.compute_share_per_rank(1).tolist() == pytest.approx([2 / 6, 1 / 6, 3 / 6])


def test_positions_follow_the_rank_on_a_logarithmic_axis():
    """The positions of a logarithmic axis's values are evenly spaced, also if the values run from high to low."""
    # --- arrange ----------------------
    recipe = ParamProductGrid(axes=(ParamAxis("a", -2.0, 1.0, 1.0, ParamNotation.NEG_POW10),), n_tuples=2)

    # --- act --------------------------
    pool = build_pool(recipe)

    # --- assert -----------------------
    assert pool.compute_positions()[:, 0].tolist() == pytest.approx([1.0, 2 / 3, 1 / 3, 0.0])


def test_the_hash_changes_with_the_valid_combinations():
    """Equal pools have the same hash, and a pool with other valid combinations has another one."""
    # --- arrange ----------------------
    recipe = build_grid(10, 8, n_tuples=10)

    # --- act / assert -----------------
    assert build_pool(recipe).compute_hash() == build_pool(recipe).compute_hash()
    assert build_pool(recipe).compute_hash() != build_pool(recipe, accept_a_below_5).compute_hash()
