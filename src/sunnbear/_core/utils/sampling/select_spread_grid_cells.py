"""This module selects cells of a grid that are spread evenly over it, with each index of each axis used evenly."""

import math
from collections import Counter

import numpy as np

from .compute_r_d_points import compute_r_d_points


def select_spread_grid_cells(*, n_selected: int, shape: tuple[int, ...]) -> np.ndarray:
    """Return `n_selected` distinct cells of a grid of `shape`, spread evenly over it, as rows of indices.

    The cells follow the first `n_selected` points of Roberts' R_d sequence, in 3 steps:

    1. The sequence gives each point 1 coordinate in ``[0, 1)`` per axis, for the grid's `d` axes.
    2. On each axis, the points are sorted by their coordinate and get the axis's indices in ascending order, so each
       point keeps its place along the axis. Each index gets a quota of points, so that every index holds about the
       same number of cells.
    3. A point on a cell that an earlier point already holds swaps its index on 1 axis with a nearby point, so that
       both points end on free cells; the swap keeps every index's count.

    Rounding each coordinate to the nearest index would leave the counts per index uneven. Ranking the points gives
    each index its quota, and keeps each point's order along every axis, so the cells keep the
    spacing of the sequence's points.

    Each index of each axis is used `floor(n_selected/n_j)` or `ceil(n_selected/n_j)` times, where `n_j` is the
    axis's length.

    Select at most a quarter of the grid's cells for an even spread. For a larger share, many points have to move off
    their evenly spread positions, so the cells that are not selected form clusters.

    The cells for 2 sizes are not nested: the cells for `n_selected + 1` may differ from those for `n_selected` in
    every cell.

    The computation uses only additions, multiplications and divisions of floats, which round the same way on every
    platform, so the cells are the same on every platform.

    References:
        Roberts, M. (2018). *The Unreasonable Effectiveness of Quasirandom Sequences*.
        https://extremelearning.com.au/unreasonable-effectiveness-of-quasirandom-sequences/

    Args:
        n_selected: The number of cells, at least 1 and at most the number of cells of the grid.
        shape: The length of each axis; each at least 1.

    Returns:
        An int64 array of shape `(n_selected, d)`, 1 row of indices per cell, in the order of their points in the
        sequence.

    Raises:
        ValueError: If `shape` is empty or has an axis shorter than 1, or if `n_selected` is out of range.
        RuntimeError: If no swap moves a point off a cell that another point holds, which happens only when `n_selected`
            is close to the number of cells of the grid.
    """
    d = len(shape)
    n_cells = math.prod(shape)
    if d == 0 or min(shape) < 1:
        raise ValueError(f"shape must have at least 1 axis, each of length at least 1 (got {shape}).")
    elif not 1 <= n_selected <= n_cells:
        raise ValueError(f"n_selected must lie between 1 and the {n_cells} cells of the grid (got {n_selected}).")
    else:
        points = compute_r_d_points(n_points=n_selected, n_dims=d)
        indices = np.empty((n_selected, d), dtype=np.int64)
        orders = []
        for axis, axis_length in enumerate(shape):
            order = np.argsort(points[:, axis], kind="stable")
            # the quotas sum to `n_selected`, differ by at most 1, and have their larger values spread evenly
            quota_per_index = np.diff((np.arange(axis_length + 1, dtype=np.int64) * n_selected) // axis_length)
            indices[order, axis] = np.repeat(np.arange(axis_length), quota_per_index)
            orders.append(order)
        _move_points_off_taken_cells(indices=indices, orders=orders, shape=shape)
        return indices


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _move_points_off_taken_cells(*, indices: np.ndarray, orders: list[np.ndarray], shape: tuple[int, ...]) -> None:
    """Move each point on a taken cell, in place, by swapping its index on 1 axis with a neighbor in that axis's order.

    The points are processed in order; a cell is taken when an earlier point holds it, and a swap keeps every index's
    count.

    Per axis, `_find_nearest_swap` gives the nearest swap that leaves both points on free cells; of these, the one
    that moves the points least, as a fraction of the axis's length, is made.

    Args:
        indices: 1 row of cell indices per point, changed in place.
        orders: Per axis, the points in the order of their coordinate on that axis.
        shape: The length of each axis, which scales a swap's index distance so that swaps on different axes compare.

    Raises:
        RuntimeError: If no swap moves a point off a taken cell.
    """
    n_points, n_dims = indices.shape
    cell_counts = Counter(map(tuple, indices.tolist()))
    # a point's rank on an axis is its place in that axis's order; argsort of a permutation is its inverse
    ranks = [np.argsort(order) for order in orders]
    taken_cells = set()
    for p in range(n_points):
        cell_p = tuple(indices[p].tolist())
        if cell_p in taken_cells:
            best_swap = None
            for axis in range(n_dims):
                swap = _find_nearest_swap(
                    p=p,
                    axis=axis,
                    indices=indices,
                    order=orders[axis],
                    p_rank=int(ranks[axis][p]),
                    cell_counts=cell_counts,
                )
                if swap is not None:
                    index_distance, q = swap
                    cost = index_distance / shape[axis]
                    if best_swap is None or cost < best_swap[0]:
                        best_swap = (cost, axis, q)
            if best_swap is None:
                raise RuntimeError(f"No swap moves point {p} off its cell {cell_p}, which another point holds.")
            _, axis, q = best_swap
            cell_q = tuple(indices[q].tolist())
            cell_counts[cell_p] -= 1
            cell_counts[cell_q] -= 1
            indices[p, axis], indices[q, axis] = indices[q, axis], indices[p, axis]
            cell_counts[tuple(indices[p].tolist())] += 1
            cell_counts[tuple(indices[q].tolist())] += 1
            if q < p:
                # q was processed already, so its new cell is taken from now on, and its old one is free
                taken_cells.discard(cell_q)
                taken_cells.add(tuple(indices[q].tolist()))
            cell_p = tuple(indices[p].tolist())
        taken_cells.add(cell_p)


def _find_nearest_swap(
    *, p: int, axis: int, indices: np.ndarray, order: np.ndarray, p_rank: int, cell_counts: Counter
) -> tuple[int, int] | None:
    """Return a swap of point `p`'s index on `axis` that frees its cell, as `(index distance, q)`; None if none does.

    The candidates are the points with a different index on `axis` that lie nearest to `p` in the axis's sorted order:
    the search widens 1 rank at a time and stops at the first rank distance that offers a valid swap.

    A swap is valid when both points end on cells that no other point holds. Among the candidates, the swap
    whose 2 indices differ least wins.

    `p_rank` is the place of `p` in `order`, and `cell_counts` counts, per cell, the points that hold it.
    """
    n_points = len(order)
    cell_p = tuple(indices[p].tolist())
    nearest_swap = None
    for rank_distance in range(1, n_points):
        for q_rank in (p_rank - rank_distance, p_rank + rank_distance):
            if 0 <= q_rank < n_points:
                q = int(order[q_rank])
                if indices[q, axis] != indices[p, axis]:
                    cell_q = tuple(indices[q].tolist())
                    new_cell_p = (*cell_p[:axis], cell_q[axis], *cell_p[axis + 1 :])
                    new_cell_q = (*cell_q[:axis], cell_p[axis], *cell_q[axis + 1 :])
                    # subtract p and q from the new cells' counts, because both points move off their current cells
                    is_new_cell_p_free = cell_counts[new_cell_p] - (new_cell_p == cell_p) - (new_cell_p == cell_q) == 0
                    is_new_cell_q_free = cell_counts[new_cell_q] - (new_cell_q == cell_p) - (new_cell_q == cell_q) == 0
                    index_distance = abs(cell_q[axis] - cell_p[axis])
                    is_valid = is_new_cell_p_free and is_new_cell_q_free
                    if is_valid and (nearest_swap is None or index_distance < nearest_swap[0]):
                        nearest_swap = (index_distance, q)
        if nearest_swap is not None:
            return nearest_swap
    return None
