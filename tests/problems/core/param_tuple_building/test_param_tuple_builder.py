"""`ParamTupleBuilder` selects the valid combinations of a recipe, or an evenly spread subset of its combinations."""

import pytest

from sunnbear._core.problems.core import ParamAxis, ParamCoupledGrid, ParamProductGrid, ParamTable
from sunnbear._core.problems.core.param_tuple_building import ParamTupleBuilder
from sunnbear._core.problems.core.param_tuple_building.grid_subset_selector import (
    GridSubsetSelectionSettings,
    GridSubsetSelector,
)
from tests.problems.helpers.example_formulas import ExampleOddPower

_AXES = (ParamAxis("a", 0.0, 9.0, 1.0), ParamAxis("b", 5.0, 5.0, 1.0), ParamAxis("c", 0.0, 0.9, 0.1))


@pytest.fixture
def builder() -> ParamTupleBuilder:
    """Return a builder whose check accepts the tuples with an odd first value."""
    return ParamTupleBuilder(check_validity=lambda p1, *_: ExampleOddPower().check_param_tuple_validity(p1))


@pytest.mark.parametrize(
    "recipe, expected",
    [
        pytest.param(
            ParamProductGrid(axes=(ParamAxis("a", 1.0, 3.0, 1.0), ParamAxis("b", 0.0, 1.0, 1.0))),
            (0, 1, 4, 5),
            id="product_grid",
        ),
        pytest.param(
            ParamCoupledGrid(axes=(ParamAxis("a", 2.0, 5.0, 1.0), ParamAxis("b", 0.0, 3.0, 1.0))),
            (1, 3),
            id="coupled_grid",
        ),
        pytest.param(ParamTable(names=("a",), rows=((7.0,), (2.0,), (1.0,))), (0, 2), id="table"),
    ],
)
def test_a_recipe_without_n_tuples_keeps_its_valid_combinations(builder, recipe, expected):
    """The indices of all combinations that the check accepts are returned, in ascending order."""
    assert builder.select_combination_indices(recipe) == expected


@pytest.mark.parametrize("n_tuples", [12, 25])
def test_a_subset_spreads_over_the_axes_with_more_than_1_value(builder, n_tuples):
    """The subset holds the corners and every value of every axis, also where the check rejects the combination."""
    # --- arrange ----------------------
    recipe = ParamProductGrid(axes=_AXES, n_tuples=n_tuples)

    # --- act --------------------------
    combination_indices = builder.select_combination_indices(recipe)

    # --- assert -----------------------
    assert len(combination_indices) == n_tuples
    assert list(combination_indices) == sorted(set(combination_indices))
    combinations = [recipe.combination_at(index) for index in combination_indices]
    assert {(0.0, 5.0, 0.0), (0.0, 5.0, 0.9), (9.0, 5.0, 0.0), (9.0, 5.0, 0.9)} <= set(combinations)
    for values, axis in zip(zip(*combinations, strict=True), _AXES, strict=True):
        assert set(values) == set(axis.values())


def test_a_subset_holds_the_cells_of_the_grid_subset_selector(builder):
    """`GridSubsetSelector` picks cells of the axes with more than 1 value, and the subset holds their combinations."""
    # --- arrange ----------------------
    a_axis, _, c_axis = _AXES
    selector = GridSubsetSelector(
        positions_per_axis=(a_axis.values_scaled_to_unit_interval(), c_axis.values_scaled_to_unit_interval()),
        n_tuples=20,
        settings=GridSubsetSelectionSettings.for_catalog(),
    )

    # --- act --------------------------
    combination_indices = builder.select_combination_indices(ParamProductGrid(axes=_AXES, n_tuples=20))

    # --- assert -----------------------
    assert list(combination_indices) == sorted(10 * i + k for i, k in selector.select_cells())


@pytest.mark.parametrize("axes", [_AXES, (ParamAxis("a", 1.0, 40.0, 1.0),), (ParamAxis("a", 1.0, 1.0, 1.0),)])
def test_the_largest_subset_holds_every_combination(builder, axes):
    """With as many tuples as the grid has combinations, every combination is picked."""
    # --- arrange ----------------------
    n_combinations = ParamProductGrid(axes=axes).n_combinations

    # --- act --------------------------
    combination_indices = builder.select_combination_indices(ParamProductGrid(axes=axes, n_tuples=n_combinations))

    # --- assert -----------------------
    assert combination_indices == tuple(range(n_combinations))


@pytest.mark.parametrize(
    "recipe",
    [
        ParamCoupledGrid(axes=_AXES, n_tuples=4),
        ParamTable(names=("a",), rows=((1.0,), (2.0,), (3.0,)), n_tuples=2),
    ],
)
def test_only_a_product_grid_can_have_a_subset(builder, recipe):
    """A recipe that is not a `ParamProductGrid` raises a `ValueError` if it has an `n_tuples`."""
    with pytest.raises(ValueError, match="Only a ParamProductGrid"):
        builder.select_combination_indices(recipe)
