"""This module selects cells of a grid that are spread evenly over it, with each index of each axis used evenly."""

import functools
import itertools
import math
from collections import Counter

import numpy as np


def select_spread_grid_cells(*, n_selected: int, shape: tuple[int, ...], include_corners: bool) -> np.ndarray:
    """Return `n_selected` distinct cells of a grid of `shape`, spread evenly over it, as rows of indices.

    The cells follow the first `n_selected` points of Roberts' R_d sequence, in 4 steps:

    1. The sequence gives each point 1 coordinate in ``[0, 1)`` per axis, for the grid's `d` axes.
    2. With `include_corners`, the point nearest to each of the `2^d` corners of the unit cube is dropped, and the
       grid's corner cell takes its place.
    3. On each axis, the points are sorted by their coordinate and get the axis's indices in ascending order, so each
       point keeps its place along the axis. Each index gets a quota of points, so that every index holds about the
       same number of cells, corners included.
    4. A point on a cell that an earlier point or a corner already holds swaps its index on 1 axis with a nearby
       point, so that both points end on free cells; the swap keeps every index's count.

    Rounding each coordinate to the nearest index would leave the counts per index uneven. Ranking the points gives
    each index its quota, and keeps each point's order along every axis, so the cells keep the
    spacing of the sequence's points.

    Each index of each axis is used `floor(n_selected/n_j)` or `ceil(n_selected/n_j)` times, `n_j` the axis's
    length. With `include_corners`, this holds only where `n_selected >= 2^(d-1)*n_j`; on an axis with `n_j >
    n_selected/2^(d-1)`, each end index holds only its `2^(d-1)` corners, and the inner indices share the other cells
    evenly.

    The cells for 2 sizes are not nested: the cells for `n_selected + 1` may differ from those for `n_selected` in
    every cell but the corners.
    The computation uses only additions, multiplications and divisions of floats, which round the same way on every
    platform, so the cells are the same on every platform.

    References:
        Roberts, M. (2018). *The Unreasonable Effectiveness of Quasirandom Sequences*.
        https://extremelearning.com.au/unreasonable-effectiveness-of-quasirandom-sequences/

    Args:
        n_selected: The number of cells; at least `2^d` with `include_corners`, at least 1 without, and at most the
            number of cells of the grid.
        shape: The length of each axis; each at least 2.
        include_corners: Whether the `2^d` corner cells are among the cells.

    Returns:
        An int64 array of shape `(n_selected, d)`, 1 row of indices per cell: the corners first, in the order of
        `itertools.product`, then the other cells in the order of their points in the sequence.

    Raises:
        ValueError: If `shape` is empty or has an axis shorter than 2, or if `n_selected` is out of range.
        RuntimeError: If no swap moves a point off a cell that another point or a corner holds, which happens only
            when `n_selected` is close to the number of cells of the grid.
    """
    d = len(shape)
    n_cells = math.prod(shape)
    n_corners = 2**d if include_corners else 0
    if d == 0 or min(shape) < 2:
        raise ValueError(f"shape must have at least 1 axis, each of length at least 2 (got {shape}).")
    elif not max(n_corners, 1) <= n_selected <= n_cells:
        raise ValueError(
            f"n_selected must lie between {max(n_corners, 1)} and the {n_cells} cells of the grid (got {n_selected})."
        )
    else:
        points = _compute_rd_points(n_points=n_selected, n_dims=d)
        if include_corners:
            corners = np.array(list(itertools.product(*((0, length - 1) for length in shape))), dtype=np.int64)
            points = _drop_points_nearest_to_corners(points=points, unit_corners=corners / (np.array(shape) - 1))
        else:
            corners = np.empty((0, d), dtype=np.int64)
        # each corner lies on an end index of every axis, and each end index holds half of the corners
        n_corners_per_end_index = n_corners // 2
        indices = np.empty((len(points), d), dtype=np.int64)
        orders = []
        for axis, axis_length in enumerate(shape):
            order = np.argsort(points[:, axis], kind="stable")
            quotas = _compute_index_quotas(
                n_selected=n_selected, axis_length=axis_length, n_corners_per_end_index=n_corners_per_end_index
            )
            indices[order, axis] = np.repeat(np.arange(axis_length), quotas)
            orders.append(order)
        _move_points_off_taken_cells(indices=indices, orders=orders, corners=corners, shape=shape)
        return np.vstack([corners, indices])


# ==================================================================================================
#  Generalized golden ratio
# ==================================================================================================
@functools.cache
def compute_generalized_golden_ratio(*, n_dims: int) -> float:
    """Return phi_d, the root above 1 of `x^(d+1) = x + 1` for `d = n_dims`, on which Roberts' R_d sequence is built.

    phi_1 is the golden ratio, and phi_2 the plastic number. Bisection between 1 and 2 finds the root to float64
    precision; it evaluates the power by repeated multiplication, not `**`, whose rounding may differ between
    platforms, so the root is the same on every platform.
    """

    def residual(x: float) -> float:
        return math.prod([x] * (n_dims + 1)) - x - 1.0

    # the residual is -1 at x = 1 and at least 1 at x = 2, and it increases between them, so the root lies between;
    # bisection stops once no float64 lies strictly between lo and hi, and the one with the smaller residual wins
    lo, hi = 1.0, 2.0
    mid = (lo + hi) / 2
    while mid not in (lo, hi):
        if residual(mid) < 0.0:
            lo = mid
        else:
            hi = mid
        mid = (lo + hi) / 2
    if abs(residual(lo)) <= abs(residual(hi)):
        return lo
    else:
        return hi


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _compute_rd_points(*, n_points: int, n_dims: int) -> np.ndarray:
    """Return the points 1 to `n_points` of Roberts' R_d sequence in `n_dims` dimensions, 1 row per point.

    The k-th point is `frac(0.5 + k*alpha_j)` on axis `j`, with `alpha_j = phi_d^-(j+1)` and phi_d the generalized
    golden ratio of `d = n_dims` (`compute_generalized_golden_ratio`).
    """
    phi = compute_generalized_golden_ratio(n_dims=n_dims)
    alphas = np.empty(n_dims)
    alphas[0] = 1.0 / phi
    for j in range(1, n_dims):
        alphas[j] = alphas[j - 1] / phi
    ks = np.arange(1, n_points + 1, dtype=np.float64)
    return (0.5 + ks[:, None] * alphas[None, :]) % 1.0


def _drop_points_nearest_to_corners(*, points: np.ndarray, unit_corners: np.ndarray) -> np.ndarray:
    """Return `points` without the point nearest to each corner, taking the corners in order.

    A point that is dropped for 1 corner is not a candidate for the next, so `len(unit_corners)` points are dropped.
    """
    is_kept = np.ones(len(points), dtype=bool)
    for unit_corner in unit_corners:
        squared_distances = np.where(is_kept, np.sum((points - unit_corner) ** 2, axis=1), np.inf)
        is_kept[np.argmin(squared_distances)] = False
    return points[is_kept]


def _compute_index_quotas(*, n_selected: int, axis_length: int, n_corners_per_end_index: int) -> np.ndarray:
    """Return how many non-corner points each index of 1 axis gets, so that its count with the corners is balanced.

    When an end index's share of a balanced split of `n_selected` is below the number of corners on it, the end
    indices hold only their corners, and the other points spread evenly over the inner indices. An axis of length 2
    always takes the balanced split: each of its 2 indices has a share of at least `n_selected // 2`, which is at
    least the number of corners on it.
    """
    balanced_counts = _compute_balanced_counts(total=n_selected, n_slots=axis_length)
    if balanced_counts[0] >= n_corners_per_end_index and balanced_counts[-1] >= n_corners_per_end_index:
        quotas = balanced_counts.copy()
        quotas[0] -= n_corners_per_end_index
        quotas[-1] -= n_corners_per_end_index
    else:
        quotas = np.zeros(axis_length, dtype=np.int64)
        quotas[1:-1] = _compute_balanced_counts(total=n_selected - 2 * n_corners_per_end_index, n_slots=axis_length - 2)
    return quotas


def _compute_balanced_counts(*, total: int, n_slots: int) -> np.ndarray:
    """Return `n_slots` counts that sum to `total`, differ by at most 1, and have their larger values spread evenly."""
    return np.diff((np.arange(n_slots + 1, dtype=np.int64) * total) // n_slots)


def _move_points_off_taken_cells(
    *, indices: np.ndarray, orders: list[np.ndarray], corners: np.ndarray, shape: tuple[int, ...]
) -> None:
    """Move each point on a taken cell, in place, by swapping its index on 1 axis with a neighbor in that axis's order.

    The points are processed in order; a cell is taken when an earlier point or a corner holds it, and a swap keeps
    every index's count.

    Per axis, `_find_nearest_swap` gives the nearest swap that leaves both points on free cells; of these, the one
    that moves the points least, as a fraction of the axis's length, is made.

    Args:
        indices: 1 row of cell indices per point, changed in place.
        orders: Per axis, the points in the order of their coordinate on that axis.
        corners: The corner cells, 1 row each; they never move.
        shape: The length of each axis, which scales a swap's index distance so that swaps on different axes compare.

    Raises:
        RuntimeError: If no swap moves a point off a taken cell.
    """
    n_points, n_dims = indices.shape
    cell_counts = Counter(map(tuple, corners.tolist())) + Counter(map(tuple, indices.tolist()))
    # a point's rank on an axis is its place in that axis's order; argsort of a permutation is its inverse
    ranks = [np.argsort(order) for order in orders]
    taken_cells = set(map(tuple, corners.tolist()))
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

    A swap is valid when both points end on cells that no other point or corner holds. Among the candidates, the swap
    whose 2 indices differ least wins.

    `p_rank` is the place of `p` in `order`, and `cell_counts` counts, per cell, the points and corners that hold it.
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
