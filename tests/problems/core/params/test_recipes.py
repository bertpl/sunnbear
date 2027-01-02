import itertools
import json

import pytest

from sunnbear._core.problems.core import (
    ParamAxis,
    ParamCoupledGrid,
    ParamNotation,
    ParamProductGrid,
    ParamRounding,
    ParamTable,
)


# ==================================================================================================
#  ParamProductGrid and ParamCoupledGrid
# ==================================================================================================
def test_product_grid():
    """A product grid gives every combination of its axes' values, the last axis varying fastest."""
    # --- arrange ----------------------
    grid = ParamProductGrid(axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 5.0, 6.0, 1.0)))

    # --- act / assert -----------------
    assert list(grid.combinations()) == [(0.0, 5.0), (0.0, 6.0), (1.0, 5.0), (1.0, 6.0)]


def test_coupled_grid_same_lengths():
    """A coupled grid of 2 axes with 2 values each gives 2 combinations, because the axes advance together."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 5.0, 6.0, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.combinations()) == [(0.0, 5.0), (1.0, 6.0)]


def test_coupled_grid_unequal_lengths():
    """Axes advance one coordinate at a time along a shared axis; lengths need not match."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 4.0, 1.0), ParamAxis("p2", 0.0, 2.0, 1.0)),  # 5 values, 3 values
    )

    # --- act --------------------------
    combinations = list(grid.combinations())

    # --- assert -----------------------
    assert combinations == [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (2.0, 1.0), (3.0, 1.0), (3.0, 2.0), (4.0, 2.0)]


@pytest.mark.parametrize("n_p1, n_p2", [(5, 3), (32, 50), (101, 11), (7, 7), (2, 9)])
def test_coupled_grid_covers_every_value(n_p1, n_p2):
    """No axis ever loses a value, and consecutive tuples differ in exactly the stepping axes."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, float(n_p1 - 1), 1.0), ParamAxis("p2", 0.0, float(n_p2 - 1), 1.0)),
    )

    # --- act --------------------------
    combinations = list(grid.combinations())

    # --- assert -----------------------
    assert {t[0] for t in combinations} == {float(i) for i in range(n_p1)}  # every p1 value appears
    assert {t[1] for t in combinations} == {float(i) for i in range(n_p2)}  # every p2 value appears
    assert max(n_p1, n_p2) <= len(combinations) <= (n_p1 - 1) + (n_p2 - 1) + 1
    assert all(a != b for a, b in itertools.pairwise(combinations))  # no repeats
    assert all(a <= b for a, b in itertools.pairwise(combinations))  # monotone in both axes


def test_coupled_grid_equal_lengths_is_a_zip():
    """Axes of equal length are combined value by value, as `zip` does."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 3.0, 1.0), ParamAxis("p2", 10.0, 13.0, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.combinations()) == [
        (0.0, 10.0),
        (1.0, 11.0),
        (2.0, 12.0),
        (3.0, 13.0),
    ]


def test_coupled_grid_all_single_value_axes():
    """Axes with 1 value each give exactly 1 combination."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 3.0, 3.0, 1.0), ParamAxis("p2", 7.0, 7.0, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.combinations()) == [(3.0, 7.0)]


def test_coupled_grid_coinciding_boundaries_step_together():
    """Axes whose position ranges share a boundary advance in the same step (2- and 4-value axes share 1/2)."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 0.0, 3.0, 1.0)),  # 2 values, 4 values
    )

    # --- act / assert -----------------
    assert list(grid.combinations()) == [
        (0.0, 0.0),
        (0.0, 1.0),
        (1.0, 2.0),  # both axes crossed the shared boundary 1/2 in one step
        (1.0, 3.0),
    ]


def test_coupled_grid_with_a_rounded_axis_follows_the_grid_argument():
    """A rounded axis advances only at the boundary where its value changes, and no tuple repeats."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(
            # p1's values are 1, 1, 2, 2, 3
            ParamAxis("p1", 0.0, 0.4, 0.1, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
            # p2 has 5 values, at the same positions as p1's grid points
            ParamAxis("p2", 0.0, 4.0, 1.0),
        ),
    )

    # --- act / assert -----------------
    assert list(grid.combinations()) == [(1.0, 0.0), (1.0, 1.0), (2.0, 2.0), (2.0, 3.0), (3.0, 4.0)]


def test_product_grid_mixed_notations_survive_combining_into_tuples():
    """Each axis's notation determines its values in the assembled tuples: the POW2 axis gives powers of 2."""
    # --- arrange ----------------------
    grid = ParamProductGrid(
        axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 0.0, 1.0, 1.0, ParamNotation.POW2)),
    )

    # --- act --------------------------
    combinations = list(grid.combinations())

    # --- assert -----------------------
    assert combinations == [(0.0, 1.0), (0.0, 2.0), (1.0, 1.0), (1.0, 2.0)]


def test_coupled_grid_three_axes():
    """A coupled grid of 3 axes of different lengths uses every value of each axis."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(
            ParamAxis("p1", 0.0, 2.0, 1.0),
            ParamAxis("p2", 0.0, 1.0, 1.0),
            ParamAxis("p3", 0.0, 3.0, 1.0),
        ),
    )

    # --- act --------------------------
    combinations = list(grid.combinations())

    # --- assert -----------------------
    assert {t[0] for t in combinations} == {0.0, 1.0, 2.0}
    assert {t[1] for t in combinations} == {0.0, 1.0}
    assert {t[2] for t in combinations} == {0.0, 1.0, 2.0, 3.0}
    assert combinations[0] == (0.0, 0.0, 0.0)
    assert combinations[-1] == (2.0, 1.0, 3.0)


def test_coupled_sweep_with_tiny_magnitude_axis():
    """An axis whose only value is -1e-05 keeps that exact value in every combination."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 2.0, 1.0), ParamAxis("p2", -1e-05, -1e-05, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.combinations()) == [
        (0.0, -1e-05),
        (1.0, -1e-05),
        (2.0, -1e-05),
    ]


# ==================================================================================================
#  ParamTable
# ==================================================================================================
def test_table_gives_its_rows_in_order_as_floats():
    """A table gives its rows in the order listed, with every value as a float."""
    # --- arrange ----------------------
    table = ParamTable(names=("n", "a"), rows=((5, 0.5), (1, 0.25), (20, 1e-05)))

    # --- act --------------------------
    combinations = list(table.combinations())

    # --- assert -----------------------
    assert table.param_names() == ("n", "a")
    assert combinations == [(5.0, 0.5), (1.0, 0.25), (20.0, 1e-05)]
    assert all(isinstance(value, float) for row in combinations for value in row)


@pytest.mark.parametrize(
    "names, rows, message",
    [
        (("n",), (), "at least 1 row"),
        (("n", "a"), ((1.0, 2.0), (3.0,)), "1 value for each"),
        (("n",), ((3.141592653589793,),), "not a valid parameter value"),
    ],
)
def test_table_rejects_a_malformed_table(names, rows, message):
    """A table without rows, with a row of the wrong length, or with an invalid value raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        ParamTable(names=names, rows=rows)


# ==================================================================================================
#  Every recipe
# ==================================================================================================
_AXES = (ParamAxis("a", 0.0, 9.0, 1.0), ParamAxis("b", 5.0, 5.0, 1.0), ParamAxis("c", 0.0, 0.9, 0.1))


@pytest.mark.parametrize(
    "recipe, n_combinations",
    [
        (ParamProductGrid(axes=_AXES), 100),
        (ParamCoupledGrid(axes=_AXES), 10),
        (ParamTable(names=("a",), rows=((1.0,), (3.0,), (2.0,))), 3),
    ],
)
def test_recipe_gives_each_combination_by_its_index(recipe, n_combinations):
    """Each index from 0 to `n_combinations - 1` gives 1 combination, and any other index raises an `IndexError`."""
    # --- act / assert -----------------
    assert recipe.n_combinations == n_combinations
    combinations = list(recipe.combinations())
    assert len(set(combinations)) == n_combinations
    assert [recipe.combination_at(index) for index in range(n_combinations)] == combinations
    for index in (-1, n_combinations):
        with pytest.raises(IndexError, match=f"none with the index {index}"):
            recipe.combination_at(index)


@pytest.mark.parametrize(
    "recipe_cls, arguments, min_tuples, max_tuples",
    [
        (ParamProductGrid, {"axes": _AXES}, 4, 100),
        (ParamProductGrid, {"axes": (ParamAxis("a", 1.0, 1.0, 1.0),)}, 1, 1),
        (ParamCoupledGrid, {"axes": _AXES}, 4, 10),
        (ParamTable, {"names": ("a", "b"), "rows": ((1.0, 2.0), (1.0, 3.0), (1.0, 4.0))}, 2, 3),
    ],
)
def test_recipe_takes_an_n_tuples_from_2_per_varied_parameter_to_all_combinations(
    recipe_cls, arguments, min_tuples, max_tuples
):
    """The smallest `n_tuples` is 2 per parameter with several values, or 1 without such a parameter. A smaller one, and
    one above the number of combinations, raise a `ValueError`."""
    # --- act / assert -----------------
    for n_tuples in (min_tuples, max_tuples):
        assert recipe_cls(**arguments, n_tuples=n_tuples).n_tuples == n_tuples
    for n_tuples in (min_tuples - 1, max_tuples + 1):
        with pytest.raises(ValueError, match=f"between {min_tuples} and {max_tuples}, because"):
            recipe_cls(**arguments, n_tuples=n_tuples)


@pytest.mark.parametrize(
    "recipe, expected",
    [
        (
            ParamProductGrid(
                axes=(ParamAxis("a", -1.0, 1.0, 1.0, ParamNotation.NEG_POW10), ParamAxis("b", 5.0, 5.0, 1.0))
            ),
            ((-10.0, -1.0, -0.1), (5.0,)),
        ),
        (
            ParamCoupledGrid(axes=(ParamAxis("a", 0.0, 2.0, 1.0), ParamAxis("b", 0.0, 1.0, 1.0))),
            ((0.0, 1.0, 2.0), (0.0, 1.0)),
        ),
        (
            ParamTable(names=("a", "b"), rows=((20, 0.5), (1, 0.5), (5, 0.25), (1, 0.25))),
            ((1.0, 5.0, 20.0), (0.25, 0.5)),
        ),
    ],
)
def test_recipe_gives_the_sorted_distinct_values_of_each_parameter(recipe, expected):
    """Each parameter's values come in ascending order, and each value once."""
    assert recipe.distinct_values_per_param() == expected


@pytest.mark.parametrize(
    "recipe, kind, other_keys",
    [
        (ParamProductGrid(axes=_AXES, n_tuples=20, summary="A."), "product_grid", {"axes"}),
        (ParamCoupledGrid(axes=_AXES, summary="A."), "coupled_grid", {"axes"}),
        (ParamTable(names=("a",), rows=((1,), (0.25,)), n_tuples=2, summary="A."), "table", {"param_names", "rows"}),
    ],
)
def test_recipe_definition_survives_a_round_trip_through_json(recipe, kind, other_keys):
    """A recipe's definition stays equal after it is written to JSON and read back, and leaves out the recipe's
    summary."""
    # --- act --------------------------
    definition = recipe.definition_to_json_values()

    # --- assert -----------------------
    assert json.loads(json.dumps(definition)) == definition
    assert definition.keys() == {"kind", "n_tuples"} | other_keys
    assert (definition["kind"], definition["n_tuples"]) == (kind, recipe.n_tuples)


# ==================================================================================================
#  Summaries
# ==================================================================================================
@pytest.mark.parametrize(
    "recipe, expected",
    [
        (
            ParamProductGrid(axes=(ParamAxis("b", 0.0, 1.0, 0.5),), summary=r"The sweep of $\param{b}$."),
            r"The sweep of $\param{b}$.",
        ),
        (
            ParamProductGrid(
                axes=(ParamAxis("b", 0.0, 1.0, 0.5, ParamNotation.POW2),), summary="A sweep in powers of 2."
            ),
            "A sweep in powers of 2.",
        ),
        (ParamProductGrid(axes=(ParamAxis("b", 0.0, 1.0, 0.5, ParamNotation.POW10),)), None),
        (ParamTable(names=("n",), rows=((1.0,),), summary="The published values."), "The published values."),
        (ParamTable(names=("n",), rows=((1.0,),)), None),
    ],
)
def test_recipe_holds_its_summary(recipe, expected):
    """A grid or a table holds the summary that it is given, and None by default."""
    assert recipe.summary == expected


# ==================================================================================================
#  Texts for a reader
# ==================================================================================================
@pytest.mark.parametrize(
    "recipe, expected",
    [
        (
            ParamProductGrid(axes=(ParamAxis("a", 0.0, 1.0, 0.5), ParamAxis("b", 1.0, 1.0, 1.0)), summary="The sweep."),
            (
                "The sweep.",
                r"$0 \rightarrow 1$",
                "All values from $0$ to $1$ in steps of $0.5$.",
                "$1$",
                "The single value $1$.",
            ),
        ),
        (
            ParamProductGrid(axes=_AXES, n_tuples=20, summary="The spread."),
            (
                "The spread.",
                r"An evenly spread subset of 20 valid combinations, out of the $10 \times 1 \times 10$ combinations of "
                "the parameters' values.",
                r"$0 \rightarrow 9$",
                "All values from $0$ to $9$ in steps of $1$.",
                "$5$",
                "The single value $5$.",
                r"$0 \rightarrow 0.9$",
                "All values from $0$ to $0.9$ in steps of $0.1$.",
            ),
        ),
        (
            ParamTable(names=("n",), rows=((1.0,), (2.0,), (3.0,)), n_tuples=2),
            ("An evenly spread subset of 2 valid combinations, out of 3.",),
        ),
        (ParamTable(names=("n",), rows=((1.0,),), summary="The published values."), ("The published values.",)),
        (ParamTable(names=("n",), rows=((1.0,),)), ()),
    ],
)
def test_recipe_texts_for_a_reader(recipe, expected):
    """A recipe's texts are its summary and the sentence on its subset, if any, then each grid axis's label and
    summary."""
    assert recipe.texts_for_a_reader() == expected
