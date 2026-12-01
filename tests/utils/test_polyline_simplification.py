"""`simplify_polyline` keeps the points of its module's rule, and widens the tolerance to fit `max_n_points`.

The numba-compiled selection is compared with a plain-Python version of the rule, which checks every point between the
last kept point and each candidate end.
"""

import itertools
import math

import numpy as np
import pytest

from sunnbear._core.utils.polyline_simplification import TOLERANCE_GROWTH_FACTOR, simplify_polyline


def _distance_to_segment(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    """Return the distance from point `p` to the segment from `a` to `b`, which differ in x."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(a[0] + t * dx - p[0], a[1] + t * dy - p[1])


def _reference_kept_idxs(x: np.ndarray, y: np.ndarray, tolerance: float) -> list[int]:
    """Return the indices of the kept points under the rule, checking each dropped point against each candidate end."""
    points = list(zip(x.tolist(), y.tolist(), strict=True))
    kept: list[int] = []
    idx = 0
    while idx < len(points):
        if math.isnan(points[idx][1]):
            kept.append(idx)
            while idx < len(points) and math.isnan(points[idx][1]):
                idx += 1
        else:
            start = idx
            while idx < len(points) and not math.isnan(points[idx][1]):
                idx += 1
            kept.append(start)
            last_kept = start
            for j in range(start + 2, idx):
                for k in range(last_kept + 1, j):
                    if _distance_to_segment(points[k], points[last_kept], points[j]) > tolerance:
                        kept.append(j - 1)
                        last_kept = j - 1
                        break
            if idx - 1 > start:
                kept.append(idx - 1)
    return kept


def _example_curve(kind: str, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Return 401 points, inside the unit square, of a random wave, a random step, or a random wave with gaps."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0.0, 1.0, 401)
    y = 0.5 + 0.4 * np.sin(2 * np.pi * rng.uniform(1.0, 20.0) * x + rng.uniform(0.0, 6.0))
    if kind == "step":
        y = np.where(x < rng.uniform(0.2, 0.8), 0.1, 0.9) + 0.01 * rng.standard_normal(len(x))
    elif kind == "gaps":
        y[rng.choice(len(x), size=30, replace=False)] = np.nan
    return x, y


# ==================================================================================================
#  The rule
# ==================================================================================================
@pytest.mark.parametrize("kind", ["wave", "step", "gaps"])
@pytest.mark.parametrize("seed", range(5))
def test_simplify_polyline_keeps_the_points_of_the_rule(kind, seed):
    """The kept points are the ones that the plain-Python version of the rule keeps."""
    # --- arrange ----------------------
    x, y = _example_curve(kind, seed)

    # --- act --------------------------
    kept_idxs, _ = simplify_polyline(x, y, tolerance=0.001, max_n_points=len(x))

    # --- assert -----------------------
    assert kept_idxs.tolist() == _reference_kept_idxs(x, y, 0.001)


@pytest.mark.parametrize("seed", range(5))
def test_simplify_polyline_keeps_every_dropped_point_within_the_tolerance(seed):
    """Every dropped point lies within the tolerance of the segment between the kept points on each side of it."""
    # --- arrange ----------------------
    x, y = _example_curve("wave", seed)

    # --- act --------------------------
    kept_idxs, _ = simplify_polyline(x, y, tolerance=0.001, max_n_points=len(x))

    # --- assert -----------------------
    for left, right in itertools.pairwise(kept_idxs):
        for k in range(left + 1, right):
            assert _distance_to_segment((x[k], y[k]), (x[left], y[left]), (x[right], y[right])) <= 0.001


def test_simplify_polyline_keeps_the_ends_of_a_line_and_the_edges_of_a_gap():
    """A line keeps its 2 ends; a gap keeps its first point and the finite points on each side of it."""
    # --- arrange ----------------------
    x = np.linspace(0.0, 1.0, 9)
    y = np.array([0.0, 0.1, 0.2, 0.3, np.nan, np.nan, 0.6, 0.7, 0.8])

    # --- act --------------------------
    kept_idxs, tolerance_used = simplify_polyline(x, y, tolerance=0.001, max_n_points=9)

    # --- assert -----------------------
    assert (kept_idxs.tolist(), tolerance_used) == ([0, 3, 4, 6, 8], 0.001)


# ==================================================================================================
#  The largest number of points
# ==================================================================================================
def test_simplify_polyline_widens_the_tolerance_until_the_points_fit():
    """With too many points, the tolerance grows by `TOLERANCE_GROWTH_FACTOR` until at most `max_n_points` remain."""
    # --- arrange ----------------------
    x, y = _example_curve("wave", 0)
    n_kept_at_tolerance, _ = simplify_polyline(x, y, tolerance=0.001, max_n_points=len(x))

    # --- act --------------------------
    kept_idxs, tolerance_used = simplify_polyline(x, y, tolerance=0.001, max_n_points=len(n_kept_at_tolerance) // 2)

    # --- assert -----------------------
    assert len(kept_idxs) <= len(n_kept_at_tolerance) // 2
    assert len(_reference_kept_idxs(x, y, tolerance_used / TOLERANCE_GROWTH_FACTOR)) > len(n_kept_at_tolerance) // 2


def test_simplify_polyline_stops_widening_past_the_bounding_box():
    """When more than `max_n_points` points are ends of stretches without gaps or first points of gaps, the tolerance
    stops growing once it exceeds the bounding box's diagonal."""
    # --- arrange ----------------------
    x = np.linspace(0.0, 1.0, 7)
    y = np.array([0.0, np.nan, 0.5, np.nan, 1.0, np.nan, 0.0])

    # --- act --------------------------
    kept_idxs, tolerance_used = simplify_polyline(x, y, tolerance=0.001, max_n_points=2)

    # --- assert -----------------------
    assert kept_idxs.tolist() == list(range(7))
    assert tolerance_used > math.hypot(1.0, 1.0)


def test_simplify_polyline_keeps_only_the_first_point_of_a_curve_without_finite_values():
    """A curve that is 1 gap keeps its first point, at the tolerance that the caller gave."""
    # --- act --------------------------
    kept_idxs, tolerance_used = simplify_polyline(
        np.linspace(0.0, 1.0, 5), np.full(5, np.nan), tolerance=0.001, max_n_points=2
    )

    # --- assert -----------------------
    assert (kept_idxs.tolist(), tolerance_used) == ([0], 0.001)
