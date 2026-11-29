"""This module selects cells of a grid that are spread evenly over it, with each index of each axis used evenly."""

import itertools
import math
from collections import Counter

import numpy as np


def select_spread_grid_cells(*, n_selected: int, shape: tuple[int, ...], include_corners: bool) -> np.ndarray:
    """Return `n_selected` distinct cells of a grid of `shape`, spread evenly over it, as rows of indices.

    The cells follow the first `n_selected` points of Roberts' R_d sequence, in 4 steps:

    1. The k-th point, for `k = 1 ... n_selected`, is `frac(0.5 + k*alpha_j)` on axis `j`, with `alpha_j =
       phi_d^-(j+1)` and `phi_d` the root above 1 of `x^(d+1) = x + 1`, for `d` axes.
    2. With `include_corners`, the point nearest to each of the `2^d` corners of the unit cube is dropped, and the
       grid's corner cell takes its place.
    3. On each axis, the points get the axis's indices in the order of their coordinate, so each point keeps its
       place along the axis. A quota per index makes each index's count, the corners' included, as even as possible.
    4. A point whose cell an earlier point or a corner holds swaps its index on 1 axis with the point nearest to it in
       that axis's order whose index differs, so that both end on free cells; the swap keeps every index's count.

    Ranking the points, not rounding each coordinate to its index, keeps the counts per index exact where rounding
    would leave them uneven, and the points keep the spacing of the sequence.

    Each index of each axis is used `floor(n_selected/n_j)` or `ceil(n_selected/n_j)` times, `n_j` the axis's
    length, but with `include_corners` only where `n_selected >= 2^(d-1)*n_j`. On a longer axis, each end index
    holds the corners' `2^(d-1)` uses, and the inner indices share the rest evenly.

    The cells depend on `n_selected` as a whole: a size of `n_selected + 1` may change every cell but the corners.
    The computation uses only additions, multiplications and divisions of floats, which round the same way on every
    platform, so the cells do too.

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
        RuntimeError: If no swap frees a taken cell, which only a grid filled close to its last cell can cause.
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
            corners = np.array(list(itertools.product(*((0, n_axis - 1) for n_axis in shape))), dtype=np.int64)
            points = _drop_points_nearest_to_corners(points=points, unit_corners=corners / (np.array(shape) - 1))
        else:
            corners = np.empty((0, d), dtype=np.int64)
        corner_uses = n_corners // 2
        indices = np.empty((len(points), d), dtype=np.int64)
        orders = []
        for axis, n_axis in enumerate(shape):
            order = np.argsort(points[:, axis], kind="stable")
            quotas = _compute_index_quotas(n_selected=n_selected, n_axis=n_axis, corner_uses=corner_uses)
            indices[order, axis] = np.repeat(np.arange(n_axis), quotas)
            orders.append(order)
        _move_points_off_taken_cells(indices=indices, orders=orders, fixed_cells=corners, shape=shape)
        return np.vstack([corners, indices])


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _compute_rd_points(*, n_points: int, n_dims: int) -> np.ndarray:
    """Return the points 1 to `n_points` of Roberts' R_d sequence in `n_dims` dimensions, 1 row per point."""
    # Newton's method from 2 descends to phi_d, the root above 1 of x^(d+1) - x - 1, which is convex there; it stops
    # once a step no longer descends. Powers are repeated multiplications, not `**`, whose rounding may differ between
    # platforms.
    phi = 2.0
    while True:
        phi_to_d = math.prod([phi] * n_dims)
        next_phi = phi - (phi_to_d * phi - phi - 1.0) / ((n_dims + 1) * phi_to_d - 1.0)
        if next_phi >= phi:
            break
        phi = next_phi
    alphas = np.empty(n_dims)
    alphas[0] = 1.0 / phi
    for j in range(1, n_dims):
        alphas[j] = alphas[j - 1] / phi
    ks = np.arange(1, n_points + 1, dtype=np.float64)
    return (0.5 + ks[:, None] * alphas[None, :]) % 1.0


def _drop_points_nearest_to_corners(*, points: np.ndarray, unit_corners: np.ndarray) -> np.ndarray:
    """Return `points` without the point nearest to each corner, taking the corners in order and each point once."""
    is_kept = np.ones(len(points), dtype=bool)
    for unit_corner in unit_corners:
        squared_distances = np.where(is_kept, np.sum((points - unit_corner) ** 2, axis=1), np.inf)
        is_kept[np.argmin(squared_distances)] = False
    return points[is_kept]


def _compute_index_quotas(*, n_selected: int, n_axis: int, corner_uses: int) -> np.ndarray:
    """Return how many non-corner points each index of 1 axis gets, so that its count with the corners is even.

    When an even count is below the corners' uses of an end index, the end indices keep only the corners' uses, and
    the other points spread evenly over the inner indices. An axis of length 2 never needs this: each of its 2 indices
    has an even count of at least `n_selected // 2`, which is at least the corners' uses.
    """
    even_counts = _compute_even_counts(total=n_selected, n_slots=n_axis)
    if even_counts[0] >= corner_uses and even_counts[-1] >= corner_uses:
        quotas = even_counts.copy()
        quotas[0] -= corner_uses
        quotas[-1] -= corner_uses
    else:
        quotas = np.zeros(n_axis, dtype=np.int64)
        quotas[1:-1] = _compute_even_counts(total=n_selected - 2 * corner_uses, n_slots=n_axis - 2)
    return quotas


def _compute_even_counts(*, total: int, n_slots: int) -> np.ndarray:
    """Return `n_slots` counts that sum to `total`, differ by at most 1, and have their larger values spread evenly."""
    return np.diff((np.arange(n_slots + 1, dtype=np.int64) * total) // n_slots)


def _move_points_off_taken_cells(
    *, indices: np.ndarray, orders: list[np.ndarray], fixed_cells: np.ndarray, shape: tuple[int, ...]
) -> None:
    """Move each point whose cell is taken by swapping 1 axis's index with a neighbor in that axis's order, in place.

    The points are taken in order; a point whose cell an earlier point or a fixed cell holds swaps its index on 1 axis
    with another point, so every index keeps its count. Among the points nearest to it in that axis's order whose
    index differs, on each axis, the swap that leaves both points on cells that no other point or fixed cell holds,
    and that moves them least, wins.

    Args:
        indices: 1 row of cell indices per point, changed in place.
        orders: Per axis, the points in the order of their coordinate on that axis.
        fixed_cells: The cells that the corners hold, 1 row each; they never move.
        shape: The length of each axis.

    Raises:
        RuntimeError: If no swap moves a point off a taken cell.
    """
    n_points, n_dims = indices.shape
    cell_counts = Counter(map(tuple, fixed_cells.tolist())) + Counter(map(tuple, indices.tolist()))
    positions = []
    for order in orders:
        position = np.empty(n_points, dtype=np.int64)
        position[order] = np.arange(n_points)
        positions.append(position)
    held_cells = set(map(tuple, fixed_cells.tolist()))
    for p in range(n_points):
        cell_p = tuple(indices[p].tolist())
        if cell_p in held_cells:
            # the cost of a swap is how far it moves both points, as a fraction of the axis's length
            best_swap = None
            for axis in range(n_dims):
                swap = _find_nearest_swap(
                    p=p,
                    axis=axis,
                    indices=indices,
                    order=orders[axis],
                    position=int(positions[axis][p]),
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
                held_cells.discard(cell_q)
                held_cells.add(tuple(indices[q].tolist()))
            cell_p = tuple(indices[p].tolist())
        held_cells.add(cell_p)


def _find_nearest_swap(
    *, p: int, axis: int, indices: np.ndarray, order: np.ndarray, position: int, cell_counts: Counter
) -> tuple[int, int] | None:
    """Return a swap of point `p`'s index on `axis` that frees its cell, as `(index distance, q)`; None if none does.

    The candidates are the points nearest to `p` in the axis's order whose index differs, at the smallest distance in
    that order that offers a valid swap; a swap is valid when both points end on cells that no other point holds.
    Among them, the swap whose 2 indices differ least wins.
    """
    n_points = len(order)
    cell_p = tuple(indices[p].tolist())
    best = None
    for distance in range(1, n_points):
        for q_position in (position - distance, position + distance):
            if 0 <= q_position < n_points:
                q = int(order[q_position])
                if indices[q, axis] != indices[p, axis]:
                    cell_q = tuple(indices[q].tolist())
                    new_p = (*cell_p[:axis], cell_q[axis], *cell_p[axis + 1 :])
                    new_q = (*cell_q[:axis], cell_p[axis], *cell_q[axis + 1 :])
                    # a cell's count among the other points leaves out p and q, which leave their cells
                    is_new_p_free = cell_counts[new_p] - (new_p == cell_p) - (new_p == cell_q) == 0
                    is_new_q_free = cell_counts[new_q] - (new_q == cell_p) - (new_q == cell_q) == 0
                    index_distance = abs(cell_q[axis] - cell_p[axis])
                    if is_new_p_free and is_new_q_free and (best is None or index_distance < best[0]):
                        best = (index_distance, q)
        if best is not None:
            return best
    return None
