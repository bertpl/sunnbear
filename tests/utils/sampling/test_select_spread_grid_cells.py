"""`select_spread_grid_cells` selects distinct cells spread evenly over a grid, with balanced counts per index."""

import math

import numpy as np
import pytest

from sunnbear._core.utils.sampling import select_spread_grid_cells


# ==================================================================================================
#  Cells
# ==================================================================================================
def test_select_spread_grid_cells():
    """The cells of a small grid follow the R_d sequence's points, ranked per axis."""
    # --- act --------------------------
    cells = select_spread_grid_cells(n_selected=5, shape=(4, 5))

    # --- assert -----------------------
    assert cells.tolist() == [[1, 0], [0, 3], [3, 1], [3, 4], [2, 2]]


@pytest.mark.parametrize(
    "shape, n_selected",
    [
        ((100, 125), 500),
        ((7,), 3),
        ((5, 7), 35),
        ((20, 25, 30), 1000),
        # axis 0 has length 1, so every cell has index 0 on it
        ((1, 5), 3),
        ((1, 1), 1),
    ],
)
def test_select_spread_grid_cells_uses_each_index_about_equally_often(shape, n_selected):
    """The cells are distinct and every axis's counts are balanced, even with every cell selected."""
    # --- act --------------------------
    cells = select_spread_grid_cells(n_selected=n_selected, shape=shape)

    # --- assert -----------------------
    assert cells.dtype == np.int64
    assert cells.shape == (n_selected, len(shape))
    assert len({tuple(cell) for cell in cells.tolist()}) == n_selected
    for axis, axis_length in enumerate(shape):
        counts = np.bincount(cells[:, axis], minlength=axis_length)
        assert counts.max() - counts.min() <= 1


def test_select_spread_grid_cells_spaces_cells_apart():
    """On 100 x 125 cells, no 2 of 500 cells are neighbors, as no 2 of the R_d sequence's first 500 points are close."""
    # --- act --------------------------
    cells = select_spread_grid_cells(n_selected=500, shape=(100, 125))

    # --- assert -----------------------
    differences = np.abs(cells[:, None, :] - cells[None, :, :])
    is_neighbor = differences.max(axis=2) <= 1
    np.fill_diagonal(is_neighbor, False)
    assert not is_neighbor.any()


# ==================================================================================================
#  Errors
# ==================================================================================================
@pytest.mark.parametrize(
    "shape, n_selected, match",
    [
        ((), 1, "shape must have at least 1 axis"),
        ((0, 5), 1, "each of length at least 1"),
        ((5, 5), 0, "n_selected must lie between 1 and the 25 cells"),
        ((5, 5), 26, "n_selected must lie between 1 and the 25 cells"),
    ],
)
def test_select_spread_grid_cells_rejects_invalid_arguments(shape, n_selected, match):
    """An empty shape, an axis shorter than 1, or a size out of range raises a `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=match):
        select_spread_grid_cells(n_selected=n_selected, shape=shape)


def test_select_spread_grid_cells_raises_when_no_swap_frees_a_cell():
    """Selecting every cell of a 4 x 4 x 4 grid leaves a point that no swap of 1 index moves to a free cell."""
    # --- act / assert -----------------
    with pytest.raises(RuntimeError, match="No swap moves point"):
        select_spread_grid_cells(n_selected=math.prod((4, 4, 4)), shape=(4, 4, 4))
