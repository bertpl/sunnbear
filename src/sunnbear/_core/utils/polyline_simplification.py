"""This module simplifies a polyline: it keeps as few of its points as a tolerance on the dropped points allows.

The rule runs from left to right:

- starting from the last kept point, the candidate end ``j`` moves right as long as every point between the last kept
  point and ``j`` lies within the tolerance of the segment between those 2 points;
- at the first ``j`` where a point between them lies farther away, point ``j - 1`` is kept and starts the next segment.

So every dropped point lies within the tolerance of the segment between the kept points on each side of it.

A NaN y-value marks a gap. The finite points at both ends of a stretch without gaps are always kept, and of each
stretch of NaN values, the first point is kept, so that a reader of the kept points sees where a gap starts.
"""

import math

import numba
import numpy as np

# `simplify_polyline` multiplies the tolerance by this factor each time more than `max_n_points` points are kept.
TOLERANCE_GROWTH_FACTOR = 1.25


def simplify_polyline(x: np.ndarray, y: np.ndarray, *, tolerance: float, max_n_points: int) -> tuple[np.ndarray, float]:
    """Return the indices of the points to keep, and the tolerance at which at most `max_n_points` of them remain.

    While more than `max_n_points` points remain, the tolerance grows by `TOLERANCE_GROWTH_FACTOR` and the rule of the
    module docstring runs again on all points.

    The tolerance stops growing once it exceeds the diagonal of the finite points' bounding box. At that tolerance, only
    the 2 ends of each stretch without gaps and the first point of each gap remain, and their number can still exceed
    `max_n_points`.

    Args:
        x: The x-values, in strictly ascending order, in units in which `tolerance` applies to both axes.
        y: The y-values, in the same units, NaN at a gap.
        tolerance: The largest distance of a dropped point from the segment that replaces it.
        max_n_points: The largest number of points to keep, unless the ends of the stretches and the first points of
            the gaps alone exceed it.

    Returns:
        The indices of the kept points in ascending order, and the tolerance that kept them.
    """
    is_not_gap = ~np.isnan(y)
    if is_not_gap.any():
        diagonal = math.hypot(np.ptp(x[is_not_gap]), np.ptp(y[is_not_gap]))
    else:
        diagonal = 0.0
    kept_idxs = _select_points_within_tolerance(x, y, tolerance)
    while len(kept_idxs) > max_n_points and tolerance <= diagonal:
        tolerance *= TOLERANCE_GROWTH_FACTOR
        kept_idxs = _select_points_within_tolerance(x, y, tolerance)
    return kept_idxs, tolerance


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _select_points_within_tolerance(x: np.ndarray, y: np.ndarray, tolerance: float) -> np.ndarray:
    """Return the indices of the kept points under the module docstring's rule, at `tolerance`.

    Each candidate segment is checked against every point between its ends, so a stretch of ``n`` points needs up to
    ``n^2 / 2`` distance computations.
    """
    n = len(x)
    is_kept = np.zeros(n, dtype=np.bool_)
    idx = 0
    while idx < n:
        if math.isnan(y[idx]):
            # --- a gap: keep its first point ----
            is_kept[idx] = True
            while idx < n and math.isnan(y[idx]):
                idx += 1
        else:
            # --- a stretch without gaps ---------
            start = idx
            while idx < n and not math.isnan(y[idx]):
                idx += 1
            stop = idx
            is_kept[start] = True
            is_kept[stop - 1] = True
            last_kept = start
            for j in range(start + 2, stop):
                for k in range(last_kept + 1, j):
                    if _distance_to_segment(x[k], y[k], x[last_kept], y[last_kept], x[j], y[j]) > tolerance:
                        is_kept[j - 1] = True
                        last_kept = j - 1
                        break
    return np.nonzero(is_kept)[0]


@numba.njit
def _distance_to_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    """Return the distance from point P to the segment from point A to point B, which differ in x."""
    dx, dy = bx - ax, by - ay
    t = min(1.0, max(0.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(ax + t * dx - px, ay + t * dy - py)
