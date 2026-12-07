"""This module samples random copies of the cells of `select_spread_grid_cells`, each shifted on the grid."""

import numpy as np

from .select_spread_grid_cells import select_spread_grid_cells


def sample_shifted_spread_grid_cells(
    *, n_samples: int, n_selected: int, shape: tuple[int, ...], rng: np.random.Generator
) -> np.ndarray:
    """Return `n_samples` random samples of `n_selected` distinct cells of a grid of `shape`, each spread evenly.

    Every sample holds the cells of `select_spread_grid_cells` without corners, moved by a shift of its own: 1 uniform
    random number of indices per axis, added to the index of every cell on that axis, modulo the axis's length.

    A cell that the shift moves off the grid on 1 side therefore enters it on the other side.

    The shift makes each sample random, and keeps the properties of the selected cells:

    - each cell of a sample is equally likely to be any cell of the grid;
    - the cells of a sample are distinct, and each index of an axis holds `floor(n_selected/n_j)` or
      `ceil(n_selected/n_j)` of them, where `n_j` is the axis's length; with `n_selected` equal to the length of every
      axis, each index of each axis holds exactly 1 cell, so the sample is a Latin hypercube sample;
    - the cells keep their distances along each axis, with the axis taken as a circle on which its 2 ends meet.

    Args:
        n_samples: The number of samples, each with a shift of its own.
        n_selected: The number of cells per sample, at least 1 and at most the number of cells of the grid.
        shape: The length of each axis; each at least 1.
        rng: The generator that draws the shifts, 1 per sample and axis.

    Returns:
        An int64 array of shape `(n_samples, n_selected, d)`, with `d` the number of axes: 1 row of indices per cell
        of each sample, in the order of the cells of `select_spread_grid_cells`.

    Raises:
        ValueError: If `shape` is empty or has an axis shorter than 1, or if `n_selected` is out of range.
        RuntimeError: If `select_spread_grid_cells` raises it, which happens only when `n_selected` is close to the
            number of cells of the grid.
    """
    cells = select_spread_grid_cells(n_selected=n_selected, shape=shape, include_corners=False)
    shifts = rng.integers(0, shape, size=(n_samples, len(shape)))
    return (cells[None, :, :] + shifts[:, None, :]) % np.array(shape, dtype=np.int64)
