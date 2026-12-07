"""`sample_shifted_spread_grid_cells` samples the cells of `select_spread_grid_cells`, each sample shifted at random."""

import math

import numpy as np
import pytest

from sunnbear._core.utils.sampling import sample_shifted_spread_grid_cells, select_spread_grid_cells


@pytest.mark.parametrize(
    "n_selected, shape",
    [
        (16, (16, 16)),  # the sample holds as many cells as each axis is long
        (10, (4, 7)),
        (12, (3, 4, 5)),
        (1, (1, 1)),  # the grid has 1 cell, which no shift moves
    ],
)
def test_each_sample_holds_the_selected_cells_moved_by_its_own_shift(n_selected, shape):
    """Each of 50 samples is the cells of `select_spread_grid_cells` plus 1 shift per axis, modulo the axis's length,
    and the samples take different shifts wherever the grid has more than 1 cell."""
    # --- arrange ----------------------
    selected = select_spread_grid_cells(n_selected=n_selected, shape=shape, include_corners=False)

    # --- act --------------------------
    samples = sample_shifted_spread_grid_cells(
        n_samples=50, n_selected=n_selected, shape=shape, rng=np.random.default_rng(6)
    )

    # --- assert -----------------------
    assert samples.dtype == np.int64
    assert samples.shape == (50, n_selected, len(shape))
    assert ((samples >= 0) & (samples < np.array(shape))).all()
    shifts = (samples - selected[None, :, :]) % np.array(shape)
    assert np.array_equal(shifts, np.broadcast_to(shifts[:, :1, :], shifts.shape))
    has_different_shifts = len(np.unique(shifts[:, 0, :], axis=0)) > 1
    assert has_different_shifts == (math.prod(shape) > 1)


def test_a_sample_of_as_many_cells_as_each_axis_is_long_holds_1_cell_per_index():
    """Each of 20 samples of 16 cells of a 16 x 16 grid holds exactly 1 cell in every row and in every column."""
    # --- act --------------------------
    samples = sample_shifted_spread_grid_cells(
        n_samples=20, n_selected=16, shape=(16, 16), rng=np.random.default_rng(7)
    )

    # --- assert -----------------------
    for axis in range(2):
        assert np.array_equal(np.sort(samples[:, :, axis], axis=1), np.broadcast_to(np.arange(16), (20, 16)))


def test_the_samples_follow_the_seed():
    """The same seed gives the same samples, and another seed gives other samples."""
    # --- act --------------------------
    samples_per_seed = [
        sample_shifted_spread_grid_cells(n_samples=10, n_selected=8, shape=(8, 8), rng=np.random.default_rng(seed))
        for seed in (1, 1, 2)
    ]

    # --- assert -----------------------
    assert np.array_equal(samples_per_seed[0], samples_per_seed[1])
    assert not np.array_equal(samples_per_seed[0], samples_per_seed[2])


def test_an_axis_without_cells_is_rejected():
    """A shape with an axis of length 0 raises the `ValueError` of `select_spread_grid_cells`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="each of length at least 1"):
        sample_shifted_spread_grid_cells(n_samples=3, n_selected=1, shape=(0, 5), rng=np.random.default_rng(1))
