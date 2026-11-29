"""`select_spread_grid_cells` selects distinct grid cells spread evenly over the grid, with even counts per index."""

import itertools
import math

import numpy as np
import pytest

from sunnbear._core.utils.spread_grid_cells import select_spread_grid_cells


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _counts_per_index(cells: np.ndarray, axis: int, n_axis: int) -> np.ndarray:
    return np.bincount(cells[:, axis], minlength=n_axis)


# ==================================================================================================
#  Cells
# ==================================================================================================
@pytest.mark.parametrize(
    "shape, include_corners, cells",
    [
        # the 4 corners, then 4 inner cells; axis 1's end indices keep only the corners' 2 uses
        ((4, 5), True, [[0, 0], [0, 4], [3, 0], [3, 4], [1, 3], [1, 2], [2, 3], [2, 1]]),
        ((4, 5), False, [[1, 0], [0, 3], [3, 1], [3, 4], [2, 2]]),
    ],
)
def test_select_spread_grid_cells(shape, include_corners, cells):
    """The cells of a small grid are the ones that the sequence's points, ranked per axis, give."""
    # --- act --------------------------
    n_selected = len(cells)
    selected = select_spread_grid_cells(n_selected=n_selected, shape=shape, include_corners=include_corners)

    # --- assert -----------------------
    assert selected.tolist() == cells


@pytest.mark.parametrize(
    "shape, n_selected",
    [
        ((100, 125), 500),
        ((100, 125), 3125),
        ((3, 100), 75),
        ((2, 50, 40), 1000),
        ((20, 25, 30), 100),
        ((20, 25, 30), 3750),
        ((5, 5, 5, 5), 156),
        ((4, 4), 4),
    ],
)
def test_select_spread_grid_cells_with_corners(shape, n_selected):
    """The cells are distinct, the corners come first, and each axis's counts are even, but for the corners' uses."""
    # --- act --------------------------
    cells = select_spread_grid_cells(n_selected=n_selected, shape=shape, include_corners=True)

    # --- assert -----------------------
    d = len(shape)
    corner_uses = 2 ** (d - 1)
    assert cells.dtype == np.int64
    assert cells.shape == (n_selected, d)
    assert len({tuple(cell) for cell in cells.tolist()}) == n_selected
    assert cells[: 2**d].tolist() == [list(corner) for corner in itertools.product(*((0, n - 1) for n in shape))]
    for axis, n_axis in enumerate(shape):
        counts = _counts_per_index(cells, axis, n_axis)
        if n_selected >= corner_uses * n_axis:
            assert counts.max() - counts.min() <= 1
        else:
            assert counts[[0, -1]].tolist() == [corner_uses, corner_uses]
            assert counts[1:-1].max() - counts[1:-1].min() <= 1


@pytest.mark.parametrize(
    "shape, n_selected",
    [((100, 125), 500), ((7,), 3), ((5, 7), 35), ((20, 25, 30), 1000)],
)
def test_select_spread_grid_cells_without_corners(shape, n_selected):
    """Without corners, the cells are distinct, and every axis's counts are even, also when every cell is selected."""
    # --- act --------------------------
    cells = select_spread_grid_cells(n_selected=n_selected, shape=shape, include_corners=False)

    # --- assert -----------------------
    assert cells.shape == (n_selected, len(shape))
    assert len({tuple(cell) for cell in cells.tolist()}) == n_selected
    for axis, n_axis in enumerate(shape):
        counts = _counts_per_index(cells, axis, n_axis)
        assert counts.max() - counts.min() <= 1


def test_select_spread_grid_cells_uses_every_index_from_the_longest_axis_on():
    """With the corners, every index of every axis is used once the size reaches the longest axis + 2^d - 2."""
    # --- arrange ----------------------
    shape = (10, 30, 20)
    n_selected = max(shape) + 2 ** len(shape) - 2

    # --- act --------------------------
    cells = select_spread_grid_cells(n_selected=n_selected, shape=shape, include_corners=True)

    # --- assert -----------------------
    for axis, n_axis in enumerate(shape):
        assert _counts_per_index(cells, axis, n_axis).min() >= 1


def test_select_spread_grid_cells_spaces_cells_apart():
    """On 100 x 125 cells, no 2 of 500 cells are neighbors, as no 2 of the sequence's first 500 points are close."""
    # --- act --------------------------
    cells = select_spread_grid_cells(n_selected=500, shape=(100, 125), include_corners=True)

    # --- assert -----------------------
    differences = np.abs(cells[:, None, :] - cells[None, :, :])
    is_neighbor = differences.max(axis=2) <= 1
    np.fill_diagonal(is_neighbor, False)
    assert not is_neighbor.any()


# ==================================================================================================
#  Errors
# ==================================================================================================
@pytest.mark.parametrize(
    "shape, n_selected, include_corners, match",
    [
        ((), 1, False, "shape must have at least 1 axis"),
        ((1, 5), 2, False, "each of length at least 2"),
        ((5, 5), 3, True, "n_selected must lie between 4 and the 25 cells"),
        ((5, 5), 0, False, "n_selected must lie between 1 and the 25 cells"),
        ((5, 5), 26, False, "n_selected must lie between 1 and the 25 cells"),
    ],
)
def test_select_spread_grid_cells_rejects_invalid_arguments(shape, n_selected, include_corners, match):
    """An empty shape, an axis shorter than 2, or a size out of range raises a `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=match):
        select_spread_grid_cells(n_selected=n_selected, shape=shape, include_corners=include_corners)


def test_select_spread_grid_cells_raises_when_no_swap_frees_a_cell():
    """Selecting every cell of a 4 x 4 x 4 grid leaves a point that no swap of 1 index moves to a free cell."""
    # --- act / assert -----------------
    with pytest.raises(RuntimeError, match="No swap moves point"):
        select_spread_grid_cells(n_selected=math.prod((4, 4, 4)), shape=(4, 4, 4), include_corners=False)
