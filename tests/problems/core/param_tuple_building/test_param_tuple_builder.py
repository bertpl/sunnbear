"""`ParamTupleBuilder` selects the valid combinations of a recipe: all of them, or an evenly spread subset."""

import pytest

from sunnbear._core.problems.core import ParamAxis, ParamCoupledGrid, ParamProductGrid, ParamTable
from sunnbear._core.problems.core.param_tuple_building import ParamTupleBuilder

from .helpers import accept_a_below_5, accept_all

_AXES = (ParamAxis("a", 0.0, 9.0, 1.0), ParamAxis("b", 5.0, 5.0, 1.0), ParamAxis("c", 0.0, 0.9, 0.1))
_GRID_WITH_N_TUPLES = ParamProductGrid(axes=_AXES, n_tuples=20)
_COUPLED_GRID_WITH_N_TUPLES = ParamCoupledGrid(
    axes=(ParamAxis("a", 0.0, 9.0, 1.0), ParamAxis("b", 0.0, 24.0, 1.0)), n_tuples=8
)
_TABLE_WITH_N_TUPLES = ParamTable(
    names=("a", "b"), rows=tuple((float(i % 6), float(2**i)) for i in range(20)), n_tuples=6
)


@pytest.mark.parametrize(
    "recipe, expected",
    [
        pytest.param(
            ParamProductGrid(axes=(ParamAxis("a", 4.0, 6.0, 1.0), ParamAxis("b", 0.0, 1.0, 1.0))),
            (0, 1),
            id="product_grid",
        ),
        pytest.param(
            ParamCoupledGrid(axes=(ParamAxis("a", 3.0, 6.0, 1.0), ParamAxis("b", 0.0, 3.0, 1.0))),
            (0, 1),
            id="coupled_grid",
        ),
        pytest.param(ParamTable(names=("a",), rows=((7.0,), (1.0,), (0.0,))), (1, 2), id="table"),
    ],
)
def test_a_recipe_without_n_tuples_keeps_its_valid_combinations(recipe, expected):
    """The indices of all combinations that the check accepts are returned, in ascending order."""
    assert ParamTupleBuilder(check_validity=accept_a_below_5).select_combination_indices(recipe) == expected


@pytest.mark.only_with_numba_jit
@pytest.mark.parametrize("recipe", [_GRID_WITH_N_TUPLES, _COUPLED_GRID_WITH_N_TUPLES, _TABLE_WITH_N_TUPLES])
def test_a_recipe_of_any_kind_gives_a_subset_of_its_valid_combinations(recipe):
    """The subset has `n_tuples` different valid combinations, in the order of the recipe, and holds the lowest and the
    highest valid value of each parameter."""
    # --- act --------------------------
    combination_indices = ParamTupleBuilder(check_validity=accept_a_below_5).select_combination_indices(recipe)

    # --- assert -----------------------
    valid_combinations = [combination for combination in recipe.combinations() if combination[0] < 5.0]
    combinations = [recipe.combination_at(index) for index in combination_indices]
    assert len(set(combinations)) == recipe.n_tuples < len(valid_combinations)
    assert list(combination_indices) == sorted(combination_indices)
    for picked_values, valid_values in zip(
        zip(*combinations, strict=True), zip(*valid_combinations, strict=True), strict=True
    ):
        assert (min(picked_values), max(picked_values)) == (min(valid_values), max(valid_values))


@pytest.mark.parametrize("axes", [_AXES, (ParamAxis("a", 1.0, 40.0, 1.0),), (ParamAxis("a", 1.0, 1.0, 1.0),)])
def test_the_largest_subset_holds_every_combination(axes):
    """With as many tuples as the grid has combinations, every combination is picked."""
    # --- arrange ----------------------
    n_combinations = ParamProductGrid(axes=axes).n_combinations
    recipe = ParamProductGrid(axes=axes, n_tuples=n_combinations)

    # --- act --------------------------
    combination_indices = ParamTupleBuilder(check_validity=accept_all).select_combination_indices(recipe)

    # --- assert -----------------------
    assert combination_indices == tuple(range(n_combinations))


def test_the_pool_of_a_builder_holds_the_combinations_that_its_check_accepts():
    """`build_pool` uses the check of the builder."""
    # --- act --------------------------
    pool = ParamTupleBuilder(check_validity=accept_a_below_5).build_pool(_GRID_WITH_N_TUPLES)

    # --- assert -----------------------
    assert pool.combination_indices.tolist() == list(range(50))  # a has 10 values, each with 10 values of c
