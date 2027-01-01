import itertools

import pytest

from sunnbear._core.problems.core import (
    ParamAxis,
    ParamCoupledGrid,
    ParamNotation,
    ParamProductGrid,
    ParamRounding,
    ParamSubsetGrid,
    ParamTable,
)
from sunnbear._core.problems.core.params import (
    ParamGridSubsetSpec,
    PrecomputedParamGridSubset,
    PrecomputedParamGridSubsetRegistry,
)
from sunnbear._core.problems.core.params.grid_subset_selector import GridSubsetSelectionSettings, GridSubsetSelector


# ==================================================================================================
#  ParamProductGrid and ParamCoupledGrid
# ==================================================================================================
def test_product_grid():
    # --- arrange ----------------------
    grid = ParamProductGrid(axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 5.0, 6.0, 1.0)))

    # --- act / assert -----------------
    assert list(grid.tuples()) == [(0.0, 5.0), (0.0, 6.0), (1.0, 5.0), (1.0, 6.0)]


def test_product_grid_finds_each_tuple_by_its_index():
    """`tuple_at` gives the same tuples as `tuples`, and `tuple_index` is its inverse."""
    # --- arrange ----------------------
    grid = ParamProductGrid(
        axes=(
            ParamAxis("p1", 0.0, 1.0, 1.0),
            ParamAxis("p2", 5.0, 5.0, 1.0),
            ParamAxis("p3", 0.0, 3.0, 1.0, ParamNotation.POW2),
            ParamAxis("p4", 0.0, 2.0, 1.0),
        )
    )
    tuples = list(grid.tuples())

    # --- act / assert -----------------
    assert [grid.tuple_at(tuple_index) for tuple_index in range(len(tuples))] == tuples
    cells = itertools.product(range(2), range(1), range(4), range(3))
    assert [grid.tuple_index(cell) for cell in cells] == list(range(len(tuples)))


@pytest.mark.parametrize("tuple_index", [-1, 6])
def test_product_grid_rejects_an_index_outside_its_tuples(tuple_index):
    """An index below 0, or at or above the number of tuples, raises an `IndexError`."""
    # --- arrange ----------------------
    grid = ParamProductGrid(axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 0.0, 2.0, 1.0)))

    # --- act / assert -----------------
    with pytest.raises(IndexError, match=f"no tuple with the index {tuple_index}"):
        grid.tuple_at(tuple_index)


def test_coupled_grid_same_lengths():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 5.0, 6.0, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [(0.0, 5.0), (1.0, 6.0)]


def test_coupled_grid_unequal_lengths():
    """Axes advance one coordinate at a time along a shared axis; lengths need not match."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 4.0, 1.0), ParamAxis("p2", 0.0, 2.0, 1.0)),  # 5 values, 3 values
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert tuples == [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (2.0, 1.0), (3.0, 1.0), (3.0, 2.0), (4.0, 2.0)]


@pytest.mark.parametrize("n_p1, n_p2", [(5, 3), (32, 50), (101, 11), (7, 7), (2, 9)])
def test_coupled_grid_covers_every_value(n_p1, n_p2):
    """No axis ever loses a value, and consecutive tuples differ in exactly the stepping axes."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, float(n_p1 - 1), 1.0), ParamAxis("p2", 0.0, float(n_p2 - 1), 1.0)),
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert {t[0] for t in tuples} == {float(i) for i in range(n_p1)}  # every p1 value appears
    assert {t[1] for t in tuples} == {float(i) for i in range(n_p2)}  # every p2 value appears
    assert max(n_p1, n_p2) <= len(tuples) <= (n_p1 - 1) + (n_p2 - 1) + 1
    assert all(a != b for a, b in itertools.pairwise(tuples))  # no repeats
    assert all(a <= b for a, b in itertools.pairwise(tuples))  # monotone in both axes


def test_coupled_grid_equal_lengths_is_a_zip():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 3.0, 1.0), ParamAxis("p2", 10.0, 13.0, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [
        (0.0, 10.0),
        (1.0, 11.0),
        (2.0, 12.0),
        (3.0, 13.0),
    ]


def test_coupled_grid_all_single_value_axes():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 3.0, 3.0, 1.0), ParamAxis("p2", 7.0, 7.0, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [(3.0, 7.0)]


def test_coupled_grid_coinciding_boundaries_step_together():
    """Axes whose position ranges share a boundary advance in the same step (2- and 4-value axes share 1/2)."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 0.0, 3.0, 1.0)),  # 2 values, 4 values
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [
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
    assert list(grid.tuples()) == [(1.0, 0.0), (1.0, 1.0), (2.0, 2.0), (2.0, 3.0), (3.0, 4.0)]


def test_product_grid_mixed_notations_survive_combining_into_tuples():
    """Each axis's notation determines its values in the assembled tuples: the POW2 axis gives powers of 2."""
    # --- arrange ----------------------
    grid = ParamProductGrid(
        axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 0.0, 1.0, 1.0, ParamNotation.POW2)),
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert tuples == [(0.0, 1.0), (0.0, 2.0), (1.0, 1.0), (1.0, 2.0)]


def test_coupled_grid_three_axes():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(
            ParamAxis("p1", 0.0, 2.0, 1.0),
            ParamAxis("p2", 0.0, 1.0, 1.0),
            ParamAxis("p3", 0.0, 3.0, 1.0),
        ),
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert {t[0] for t in tuples} == {0.0, 1.0, 2.0}
    assert {t[1] for t in tuples} == {0.0, 1.0}
    assert {t[2] for t in tuples} == {0.0, 1.0, 2.0, 3.0}
    assert tuples[0] == (0.0, 0.0, 0.0)
    assert tuples[-1] == (2.0, 1.0, 3.0)


def test_coupled_sweep_with_tiny_magnitude_axis():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 2.0, 1.0), ParamAxis("p2", -1e-05, -1e-05, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [
        (0.0, -1e-05),
        (1.0, -1e-05),
        (2.0, -1e-05),
    ]


# ==================================================================================================
#  ParamSubsetGrid
# ==================================================================================================
def _subset_grid(n_tuples: int, summary: str | None = None) -> ParamSubsetGrid:
    """Return a subset grid of 3 axes, of 10, 1 and 10 values."""
    return ParamSubsetGrid(
        axes=(ParamAxis("a", 0.0, 9.0, 1.0), ParamAxis("b", 5.0, 5.0, 1.0), ParamAxis("c", 0.0, 0.9, 0.1)),
        n_tuples=n_tuples,
        summary=summary,
    )


@pytest.mark.parametrize("n_tuples", [12, 25])
def test_subset_grid_spreads_over_the_axes_with_more_than_1_value(n_tuples):
    """The subset holds the corners and every value of every axis; an axis with 1 value keeps it throughout."""
    # --- arrange ----------------------
    grid = _subset_grid(n_tuples)

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert len(set(tuples)) == n_tuples
    assert {(0.0, 5.0, 0.0), (0.0, 5.0, 0.9), (9.0, 5.0, 0.0), (9.0, 5.0, 0.9)} <= set(tuples)
    assert {t[0] for t in tuples} == set(grid.axes[0].values())
    assert {t[1] for t in tuples} == {5.0}
    assert {t[2] for t in tuples} == set(grid.axes[2].values())


def test_subset_grid_takes_the_cells_of_the_grid_subset_selector():
    """The subset holds the tuples of the cells that `GridSubsetSelector` picks for the axes with more than 1 value, in
    the order of the axes' Cartesian product."""
    # --- arrange ----------------------
    grid = _subset_grid(20)
    a_axis, _, c_axis = grid.axes
    selector = GridSubsetSelector(
        positions_per_axis=(a_axis.values_scaled_to_unit_interval(), c_axis.values_scaled_to_unit_interval()),
        n_tuples=20,
        settings=GridSubsetSelectionSettings.for_catalog(),
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert tuples == [(a_axis.values()[i], 5.0, c_axis.values()[k]) for i, k in sorted(selector.select_cells())]


def test_subset_grid_takes_its_precomputed_tuples(monkeypatch):
    """Where a subset is precomputed, `tuples` takes those tuples, and max-div doesn't run."""
    # --- arrange ----------------------
    grid = _subset_grid(4)
    precomputed_subset = PrecomputedParamGridSubset(axes=grid.axes, tuple_indices=(0, 1, 50, 99))
    monkeypatch.setattr(
        PrecomputedParamGridSubsetRegistry, "_subsets_by_spec", {precomputed_subset.subset_spec: precomputed_subset}
    )
    monkeypatch.setattr(ParamSubsetGrid, "pick_tuple_indices", lambda _self: pytest.fail("max-div ran"))

    # --- act / assert -----------------
    assert list(grid.tuples()) == [(0.0, 5.0, 0.0), (0.0, 5.0, 0.1), (5.0, 5.0, 0.0), (9.0, 5.0, 0.9)]


def test_the_subset_spec_leaves_out_the_summary():
    """Subset grids that differ only in their summary have the same spec: their axes and number of tuples."""
    # --- arrange ----------------------
    grid = _subset_grid(20, summary="The spread.")

    # --- act / assert -----------------
    assert grid.subset_spec == _subset_grid(20).subset_spec == ParamGridSubsetSpec(axes=grid.axes, n_tuples=20)


@pytest.mark.parametrize(
    "axes, min_tuples, max_tuples",
    [
        ((ParamAxis("a", 0.0, 9.0, 1.0), ParamAxis("b", 5.0, 5.0, 1.0), ParamAxis("c", 0.0, 9.0, 1.0)), 4, 100),
        ((ParamAxis("a", 1.0, 40.0, 1.0), ParamAxis("b", 5.0, 5.0, 1.0)), 2, 40),
        ((ParamAxis("a", 1.0, 1.0, 1.0),), 1, 1),
    ],
)
def test_subset_grid_takes_every_size_from_the_corners_to_all_combinations(axes, min_tuples, max_tuples):
    """The smallest and the largest size give that many distinct tuples, and a size beyond them raises a
    `ValueError`."""
    # --- act / assert -----------------
    for n_tuples in (min_tuples, max_tuples):
        assert len(set(ParamSubsetGrid(axes=axes, n_tuples=n_tuples).tuples())) == n_tuples
    for n_tuples in (min_tuples - 1, max_tuples + 1):
        with pytest.raises(ValueError, match="A ParamSubsetGrid of axes of lengths"):
            ParamSubsetGrid(axes=axes, n_tuples=n_tuples)


# ==================================================================================================
#  ParamTable
# ==================================================================================================
def test_table_yields_its_rows_in_order_as_floats():
    """A table yields its rows in the order listed, with every value as a float."""
    # --- arrange ----------------------
    table = ParamTable(names=("n", "a"), rows=((5, 0.5), (1, 0.25), (20, 1e-05)))

    # --- act --------------------------
    tuples = list(table.tuples())

    # --- assert -----------------------
    assert table.param_names() == ("n", "a")
    assert tuples == [(5.0, 0.5), (1.0, 0.25), (20.0, 1e-05)]
    assert all(isinstance(value, float) for row in tuples for value in row)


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
            _subset_grid(20, summary="The spread."),
            (
                "The spread.",
                r"$0 \rightarrow 9$",
                "All values from $0$ to $9$ in steps of $1$.",
                "$5$",
                "The single value $5$.",
                r"$0 \rightarrow 0.9$",
                "All values from $0$ to $0.9$ in steps of $0.1$.",
                r"An evenly spread subset of 20 of the $10 \times 1 \times 10$ combinations of the "
                "parameters' values.",
            ),
        ),
        (ParamTable(names=("n",), rows=((1.0,),), summary="The published values."), ("The published values.",)),
        (ParamTable(names=("n",), rows=((1.0,),)), ()),
    ],
)
def test_recipe_texts_for_a_reader(recipe, expected):
    """A recipe's texts are its summary, if any, then each grid axis's label and summary, then a subset grid's size."""
    assert recipe.texts_for_a_reader() == expected
