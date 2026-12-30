"""`GridSubsetSelector` picks the corners of a grid and other cells that are spread evenly over it."""

import itertools
import math
from types import SimpleNamespace

import numpy as np
import pytest

from sunnbear._core.problems.core import grid_subset_selector
from sunnbear._core.problems.core.grid_subset_selector import GridSubsetSelectionSettings, GridSubsetSelector

_VARIABLE = "SUNNBEAR_TESTS_FAST_GRID_SUBSET_SELECTION"


def _selector(
    shape: tuple[int, ...], n_tuples: int, settings: GridSubsetSelectionSettings | None = None
) -> GridSubsetSelector:
    """Return a selector for a grid of evenly spaced positions, with the settings of the catalog by default."""
    return GridSubsetSelector(
        positions_per_axis=tuple(tuple(np.linspace(0.0, 1.0, n_values).tolist()) for n_values in shape),
        n_tuples=n_tuples,
        settings=settings or GridSubsetSelectionSettings.for_catalog(),
    )


def _geomean_separation(cells: np.ndarray, shape: tuple[int, ...]) -> float:
    """Return the geometric mean of the distance from each cell to the nearest other cell, in the unit cube."""
    positions = cells / (np.array(shape) - 1)
    distances = np.sqrt(((positions[:, np.newaxis] - positions[np.newaxis]) ** 2).sum(axis=-1))
    np.fill_diagonal(distances, np.inf)
    return float(np.exp(np.log(distances.min(axis=1)).mean()))


# ==================================================================================================
#  The picked cells, with the settings of the catalog
# ==================================================================================================
# max-div picks from a preselection of the large grid, which has 60,000 cells, and from all cells of the others.
_GRIDS = [
    pytest.param((30, 20), 80, id="2_axes"),
    pytest.param((12, 3, 9), 50, id="an_axis_of_3_values"),
    pytest.param((50, 40, 30), 100, id="large_grid"),
    pytest.param((100, 4), 60, id="an_axis_longer_than_the_subset"),
]


@pytest.mark.parametrize("shape, n_tuples", _GRIDS)
def test_the_corners_come_first_and_the_cells_differ(shape, n_tuples):
    """The picked cells are `n_tuples` different cells of the grid, the corners first."""
    # --- act --------------------------
    cells = _selector(shape, n_tuples).select_cells()

    # --- assert -----------------------
    assert list(cells[: 2 ** len(shape)]) == list(itertools.product(*((0, n_values - 1) for n_values in shape)))
    assert len(set(cells)) == len(cells) == n_tuples
    assert all(0 <= index < n_values for cell in cells for index, n_values in zip(cell, shape, strict=True))


@pytest.mark.parametrize("shape, n_tuples", _GRIDS)
def test_each_index_between_the_ends_is_used_at_least_its_average_number_of_times(shape, n_tuples):
    """The average is the smaller of the equal share, and of what the corners leave for the indices between the ends."""
    # --- arrange / act ----------------
    cells = np.array(_selector(shape, n_tuples).select_cells())

    # --- assert -----------------------
    for i_axis, n_values in enumerate(shape):
        average = min(n_tuples / n_values, (n_tuples - 2 ** len(shape)) / (n_values - 2))
        counts = np.bincount(cells[:, i_axis], minlength=n_values)
        assert counts[1:-1].min() >= math.floor(average)


@pytest.mark.parametrize("shape, n_tuples", _GRIDS)
def test_the_cells_are_spread_more_evenly_than_random_cells(shape, n_tuples):
    """The geomean separation is larger than that of each of 20 random subsets that hold the corners too."""
    # --- arrange ----------------------
    rng = np.random.default_rng(1)
    corners = list(itertools.product(*((0, n_values - 1) for n_values in shape)))
    flat_corners = np.ravel_multi_index(tuple(np.transpose(corners)), shape)
    flat_others = np.setdiff1d(np.arange(math.prod(shape)), flat_corners)
    random_subsets = [
        np.concatenate([flat_corners, rng.choice(flat_others, n_tuples - len(corners), replace=False)])
        for _ in range(20)
    ]

    # --- act --------------------------
    cells = np.array(_selector(shape, n_tuples).select_cells())

    # --- assert -----------------------
    highest_of_random = max(
        _geomean_separation(np.stack(np.unravel_index(subset, shape), axis=1), shape) for subset in random_subsets
    )
    assert _geomean_separation(cells, shape) > highest_of_random


@pytest.mark.parametrize("shape, n_tuples", _GRIDS)
def test_a_second_solve_picks_the_same_cells(shape, n_tuples):
    """The solve itself is repeatable: the second call goes around the cache of `select_cells`."""
    # --- arrange ----------------------
    selector = _selector(shape, n_tuples)

    # --- act / assert -----------------
    assert GridSubsetSelector.select_cells.__wrapped__(selector) == selector.select_cells()


# ==================================================================================================
#  Extreme sizes
# ==================================================================================================
@pytest.mark.parametrize("shape", [(), (7,), (4, 3)])
def test_the_smallest_and_the_largest_subset(shape):
    """The smallest subset holds only the corners, and the largest one every cell."""
    # --- arrange ----------------------
    corners = set(itertools.product(*((0, n_values - 1) for n_values in shape)))
    all_cells = set(itertools.product(*(range(n_values) for n_values in shape)))

    # --- act / assert -----------------
    assert set(_selector(shape, len(corners)).select_cells()) == corners
    assert set(_selector(shape, len(all_cells)).select_cells()) == all_cells


def test_a_preselection_holds_at_least_as_many_cells_as_the_subset():
    """A subset larger than the settings' preselection still gets all of its cells."""
    # --- arrange ----------------------
    settings = GridSubsetSelectionSettings(preselection_size=10, n_iterations_per_tuple=1)

    # --- act --------------------------
    cells = _selector((30, 30), 40, settings).select_cells()

    # --- assert -----------------------
    assert len(set(cells)) == 40


def test_a_missing_corner_raises(monkeypatch):
    """A solution without a corner of the grid raises a `RuntimeError`."""

    # --- arrange ----------------------
    class LastItemsSolverBuilder:
        """A stand-in for max-div's solver builder, whose solution leaves out the first items, the corners."""

        def __init__(self, problem):
            self.solution = SimpleNamespace(i_selected=np.arange(problem.n - problem.k, problem.n))

        def __getattr__(self, name):
            return lambda *args, **kwargs: self

        def solve(self, **kwargs):
            return self.solution

    monkeypatch.setattr(grid_subset_selector, "MaxDivSolverBuilder", LastItemsSolverBuilder)

    # --- act / assert -----------------
    with pytest.raises(RuntimeError, match="left out a corner"):
        _selector((6, 5), 11).select_cells()


# ==================================================================================================
#  GridSubsetSelectionSettings
# ==================================================================================================
@pytest.mark.parametrize(
    "value, expected",
    [
        (None, GridSubsetSelectionSettings.for_catalog()),
        ("0", GridSubsetSelectionSettings.for_catalog()),
        ("1", GridSubsetSelectionSettings.for_tests()),
    ],
)
def test_only_the_environment_variable_of_the_tests_switches_to_their_settings(monkeypatch, value, expected):
    """Without the variable, the settings are those of the catalog."""
    # --- arrange ----------------------
    if value is None:
        monkeypatch.delenv(_VARIABLE)
    else:
        monkeypatch.setenv(_VARIABLE, value)

    # --- act / assert -----------------
    assert GridSubsetSelectionSettings.from_environment() == expected
