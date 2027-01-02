"""`ParamTupleBuilder` keeps the valid combinations of a recipe: all of them, or those of an evenly spread subset."""

import pytest

from sunnbear._core.problems.core import (
    ParamAxis,
    ParamConditionsEnum,
    ParamCoupledGrid,
    ParamProductGrid,
    ParamTable,
    ParamTupleValidity,
)
from sunnbear._core.problems.core.param_tuple_building import (
    ParamTupleBuilder,
    PrecomputedParamTuples,
    PrecomputedParamTuplesRegistry,
)
from sunnbear._core.problems.core.param_tuple_building.grid_subset_selector import (
    GridSubsetSelectionSettings,
    GridSubsetSelector,
)

_AXES = (ParamAxis("a", 0.0, 9.0, 1.0), ParamAxis("b", 5.0, 5.0, 1.0), ParamAxis("c", 0.0, 0.9, 0.1))


class _Conditions(ParamConditionsEnum):
    """`_Conditions` holds the condition of `_accept_a_below_5`."""

    A_IS_BELOW_5 = r"$\param{a} < 5$"


def _accept_all(*params: float) -> ParamTupleValidity:
    """Accept every parameter tuple."""
    return ParamTupleValidity.new_valid()


def _accept_a_below_5(a: float, *other_params: float) -> ParamTupleValidity:
    """Accept a parameter tuple whose first value is below 5."""
    if a < 5.0:
        return ParamTupleValidity.new_valid()
    else:
        return ParamTupleValidity.new_invalid(_Conditions.A_IS_BELOW_5)


def _builder(check_validity=_accept_all, *, formula_stable_id: str | None = None) -> ParamTupleBuilder:
    """Return a builder for a formula with this check, without a stable id by default."""
    return ParamTupleBuilder(check_validity=check_validity, formula_stable_id=formula_stable_id)


@pytest.fixture
def no_max_div(monkeypatch):
    """Let the test fail if max-div picks tuples."""
    monkeypatch.setattr(GridSubsetSelector, "select_cells", lambda _self: pytest.fail("max-div ran"))


# ==================================================================================================
#  build
# ==================================================================================================
@pytest.mark.parametrize(
    "recipe, expected",
    [
        pytest.param(
            ParamProductGrid(axes=(ParamAxis("a", 4.0, 6.0, 1.0), ParamAxis("b", 0.0, 1.0, 1.0))),
            ((4.0, 0.0), (4.0, 1.0)),
            id="product_grid",
        ),
        pytest.param(
            ParamCoupledGrid(axes=(ParamAxis("a", 3.0, 6.0, 1.0), ParamAxis("b", 0.0, 3.0, 1.0))),
            ((3.0, 0.0), (4.0, 1.0)),
            id="coupled_grid",
        ),
        pytest.param(ParamTable(names=("a",), rows=((7.0,), (1.0,), (0.0,))), ((1.0,), (0.0,)), id="table"),
    ],
)
def test_a_recipe_without_n_tuples_keeps_its_valid_combinations(recipe, expected):
    """All combinations that the check accepts are kept, in the order of the recipe."""
    assert _builder(_accept_a_below_5).build(recipe) == expected


@pytest.mark.parametrize("n_tuples", [12, 25])
def test_a_subset_spreads_over_the_axes_with_more_than_1_value(n_tuples):
    """The subset holds the corners and every value of every axis; an axis with 1 value keeps it throughout."""
    # --- act --------------------------
    tuples = _builder().build(ParamProductGrid(axes=_AXES, n_tuples=n_tuples))

    # --- assert -----------------------
    assert len(set(tuples)) == n_tuples
    assert {(0.0, 5.0, 0.0), (0.0, 5.0, 0.9), (9.0, 5.0, 0.0), (9.0, 5.0, 0.9)} <= set(tuples)
    for values, axis in zip(zip(*tuples, strict=True), _AXES, strict=True):
        assert set(values) == set(axis.values())


def test_a_subset_holds_the_valid_ones_of_the_cells_of_the_grid_subset_selector():
    """`GridSubsetSelector` picks from all combinations of the axes with more than 1 value. The subset holds those
    of its cells that the check accepts, in the order of the recipe."""
    # --- arrange ----------------------
    a_axis, _, c_axis = _AXES
    selector = GridSubsetSelector(
        positions_per_axis=(a_axis.values_scaled_to_unit_interval(), c_axis.values_scaled_to_unit_interval()),
        n_tuples=20,
        settings=GridSubsetSelectionSettings.for_catalog(),
    )

    # --- act --------------------------
    tuples = _builder(_accept_a_below_5).build(ParamProductGrid(axes=_AXES, n_tuples=20))

    # --- assert -----------------------
    picked_tuples = [(a_axis.values()[i], 5.0, c_axis.values()[k]) for i, k in sorted(selector.select_cells())]
    assert list(tuples) == [param_tuple for param_tuple in picked_tuples if param_tuple[0] < 5.0]


@pytest.mark.parametrize("axes", [_AXES, (ParamAxis("a", 1.0, 40.0, 1.0),), (ParamAxis("a", 1.0, 1.0, 1.0),)])
def test_the_largest_subset_holds_every_combination(axes):
    """With as many tuples as the grid has combinations, every combination is picked."""
    # --- arrange ----------------------
    grid = ParamProductGrid(axes=axes)

    # --- act --------------------------
    tuples = _builder().build(ParamProductGrid(axes=axes, n_tuples=grid.n_combinations))

    # --- assert -----------------------
    assert tuples == tuple(grid.combinations())


def test_a_subset_takes_its_precomputed_tuples(monkeypatch, no_max_div):
    """Where the formula's tuples are precomputed, those that are valid are taken, and max-div doesn't run."""
    # --- arrange ----------------------
    recipe = ParamProductGrid(axes=_AXES, n_tuples=4)
    precomputed_param_tuples = PrecomputedParamTuples(
        formula_stable_id="id1",
        recipe_definition=recipe.definition_to_json_values(),
        combination_indices=(0, 1, 50, 99),
    )
    monkeypatch.setattr(PrecomputedParamTuplesRegistry, "_precomputed_param_tuples", (precomputed_param_tuples,))

    # --- act / assert -----------------
    tuples = _builder(_accept_a_below_5, formula_stable_id="id1").build(recipe)
    assert tuples == ((0.0, 5.0, 0.0), (0.0, 5.0, 0.1))


@pytest.mark.parametrize(
    "recipe",
    [
        ParamCoupledGrid(axes=_AXES, n_tuples=4),
        ParamTable(names=("a",), rows=((1.0,), (2.0,), (3.0,)), n_tuples=2),
    ],
)
def test_only_a_product_grid_can_have_a_subset(recipe):
    """Another recipe with an `n_tuples` raises a `ValueError`."""
    with pytest.raises(ValueError, match="Only a ParamProductGrid"):
        _builder().build(recipe)


# ==================================================================================================
#  precompute_tuples
# ==================================================================================================
def _stored_tuples(recipe) -> PrecomputedParamTuples:
    """Return stored tuples of `recipe`, with other indices than those that max-div picks."""
    return PrecomputedParamTuples(
        formula_stable_id="id1", recipe_definition=recipe.definition_to_json_values(), combination_indices=(3, 4)
    )


def test_precompute_tuples_returns_stored_tuples_that_are_up_to_date(no_max_div):
    """Stored tuples of the same recipe are returned as they are, and max-div doesn't run."""
    # --- arrange ----------------------
    recipe = ParamProductGrid(axes=(ParamAxis("a", 0.0, 9.0, 1.0),), n_tuples=2)
    stored = _stored_tuples(recipe)

    # --- act / assert -----------------
    assert _builder(formula_stable_id="id1").precompute_tuples(recipe, stored=stored) is stored


@pytest.mark.parametrize(
    "stored", [None, _stored_tuples(ParamProductGrid(axes=(ParamAxis("a", 0.0, 8.0, 1.0),), n_tuples=2))]
)
def test_precompute_tuples_picks_missing_and_stale_tuples(stored):
    """Without stored tuples, or with those of a recipe with other axes, max-div picks the tuples."""
    # --- arrange ----------------------
    recipe = ParamProductGrid(axes=(ParamAxis("a", 0.0, 9.0, 1.0),), n_tuples=2)

    # --- act --------------------------
    precomputed_param_tuples = _builder(formula_stable_id="id1").precompute_tuples(recipe, stored=stored)

    # --- assert -----------------------
    assert precomputed_param_tuples == PrecomputedParamTuples(
        formula_stable_id="id1",
        recipe_definition=recipe.definition_to_json_values(),
        combination_indices=(0, 9),  # the 2 corners of a grid with 1 axis
    )


def test_precompute_tuples_needs_a_stable_id():
    """A formula without a stable id raises a `ValueError`, because its tuples could not be found again."""
    with pytest.raises(ValueError, match="stable id"):
        _builder().precompute_tuples(ParamProductGrid(axes=_AXES, n_tuples=4), stored=None)
