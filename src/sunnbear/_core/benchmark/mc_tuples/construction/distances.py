"""The distance functions give max-div the cyclic distance between 2 base tuples, each standing for its 4 tuples.

Each axis is a circle on which 0 and 1 meet: the distance between 2 values on an axis is the shorter of the 2 arcs
between them, `min(d, 1 - d)` for a difference `d`, so the unit square becomes a torus. A circle and a line leave
different numbers of gaps:

- on a circle, the `k` values of a size leave `k` gaps, so the next size's `k` new values fit 1 per gap;
- on a line whose 2 ends are occupied, `k` values leave `k - 1` gaps, and 1 gap has to take 2 new values.

A candidate of the max-div problem is a base tuple, which stands for its 4 tuples (`rotations`).

A rotation keeps every cyclic distance, so the shortest distance between the 4 tuples of base tuple p and the 4 tuples
of base tuple q is the shortest distance from p to the 4 tuples of q; each of the 4 tuples of p has the same
nearest-neighbor distance.

A tuple's nearest neighbor can also be 1 of its rotational siblings, the other 3 tuples of its own base tuple. max-div
measures each selected candidate's distance to its nearest other selected candidate, and a base tuple's rotational
siblings are no candidates. So on its own, max-div would see a base tuple next to the center of the square, or next to
a diagonal, as well separated, while its own 4 tuples crowd each other.

The dummy rotational sibling tuple makes max-div count these neighbors: every problem holds it at index 0, as a vector
with u < 0 that stands for no real tuple, and every selection includes it. The distance functions recognize it by its
u < 0, and give, as its distance to a base tuple, that base tuple's distance to its nearest rotational sibling. That
distance thereby enters the base tuple's nearest-neighbor distance. max-div calls a distance function with the vector
of the lower index first, so the dummy rotational sibling tuple is always the first vector.

Along an axis, the 4 tuples of a base tuple hold 4 values, its u and v and their mirrors 1 - u and 1 - v, but max-div
gives each candidate only 1 nearest-neighbor distance.

One metric serves both axes: it takes the shortest distance between a value of 1 base tuple and a value or mirror of
the other. The first base tuple's mirrors need no separate check, because mirroring both values keeps their cyclic
distance.

A base tuple's nearest-neighbor distance along an axis is then the smaller of the nearest-neighbor distances of its u
and its v, and this distance is the same along u and along v.

Every value of a base tuple lies in (0, 0.5), because `MCTuplesPopulation` draws it there; the float32 copy of each
value, which max-div works on, lies there too. The distance functions use 2 formulas that hold only on that half of the
circle, and give wrong distances for values above 0.5; they need fewer operations than `min(d, 1 - d)`, and max-div
evaluates them many times per iteration:

- the distance between 2 values `a` and `b` is `|a - b|`;
- the distance from a value `a` to the mirror `1 - b` of another value `b` is the smaller of `a + b` and `1 - a - b`.

numba compiles the distance functions that max-div calls through `DistanceMetric.custom`, so they are module-level.
"""

import numba
import numpy as np
from max_div.metrics import DistanceMetric

# The dummy rotational sibling tuple lies outside the unit square, so that a distance function recognizes it by its
# u < 0.
DUMMY_ROTATIONAL_SIBLING_TUPLE = np.array([-1.0, -1.0])


@numba.njit(fastmath={"reassoc", "contract"})
def _lower_half_distance_to_mirror(a: float, b: float) -> float:
    """Return the cyclic distance from `a` to the mirror `1 - b`, with `a` and `b` in [0, 0.5].

    The 2 arcs between `a` and `1 - b` are `1 - a - b` and `a + b`.
    """
    a_plus_b = a + b
    return min(1.0 - a_plus_b, a_plus_b)


@numba.njit(fastmath={"reassoc", "contract"})
def _lower_half_distance_to_value_or_mirror(a: float, b: float) -> float:
    """Return the cyclic distance from `a` to the nearer of `b` and its mirror `1 - b`, with `a` and `b` in [0, 0.5].

    The distance to the mirror is the smaller of `1 - a - b` and `a + b`, and `a + b` is never below `|a - b|`, so only
    `1 - a - b` can be smaller than the distance to `b`.
    """
    return min(abs(a - b), 1.0 - a - b)


@numba.njit(fastmath={"reassoc", "contract"})
def base_tuple_squared_l2_distance(a: np.ndarray, b: np.ndarray) -> float:
    """Return the smallest squared cyclic L2 distance between base tuple `a` and the 4 tuples of base tuple `b`.

    Every value of `a` and `b` must lie in [0, 0.5], except those of the dummy rotational sibling tuple; a value above
    0.5 gives a wrong distance.

    With the dummy rotational sibling tuple as `a` (the module docstring explains it), return the squared distance from
    `b` to the nearer of its rotations by 90 and by 180 degrees; its rotation by 270 degrees lies as far from it as its
    rotation by 90 degrees.
    """
    # The rotations of `b` by 0, 90, 180 and 270 degrees are (u, v), (1 - v, u), (1 - u, 1 - v) and (v, 1 - u), so
    # each coordinate of a rotation is a value of `b` or the mirror of one, and its distance to the tuple that it is
    # compared with uses 1 of the 2 formulas of the module docstring.
    b_u, b_v = float(b[0]), float(b[1])
    # `a` is the dummy rotational sibling tuple, the only vector with u < 0
    if a[0] < 0.0:
        du_90 = _lower_half_distance_to_mirror(b_u, b_v)
        dv_90 = abs(b_v - b_u)
        du_180 = _lower_half_distance_to_mirror(b_u, b_u)
        dv_180 = _lower_half_distance_to_mirror(b_v, b_v)
        return min(du_90 * du_90 + dv_90 * dv_90, du_180 * du_180 + dv_180 * dv_180)
    else:
        a_u, a_v = float(a[0]), float(a[1])
        du_0, dv_0 = abs(a_u - b_u), abs(a_v - b_v)
        du_90, dv_90 = _lower_half_distance_to_mirror(a_u, b_v), abs(a_v - b_u)
        du_180, dv_180 = _lower_half_distance_to_mirror(a_u, b_u), _lower_half_distance_to_mirror(a_v, b_v)
        du_270, dv_270 = abs(a_u - b_v), _lower_half_distance_to_mirror(a_v, b_u)
        return min(
            du_0 * du_0 + dv_0 * dv_0,
            du_90 * du_90 + dv_90 * dv_90,
            du_180 * du_180 + dv_180 * dv_180,
            du_270 * du_270 + dv_270 * dv_270,
        )


@numba.njit(fastmath={"reassoc", "contract"})
def base_tuple_value_distance(a: np.ndarray, b: np.ndarray) -> float:
    """Return the smallest cyclic distance between a value of base tuple `a` and a value or mirror of base tuple `b`.

    Every value of `a` and `b` must lie in [0, 0.5], except those of the dummy rotational sibling tuple; a value above
    0.5 gives a wrong distance.

    With the dummy rotational sibling tuple as `a` (the module docstring explains it), return the smallest of 3
    distances: from the u of `b` to its v or to 1 - v, from u to 1 - u, and from v to 1 - v.
    """
    b_u, b_v = float(b[0]), float(b[1])
    # `a` is the dummy rotational sibling tuple, the only vector with u < 0
    if a[0] < 0.0:
        return min(
            _lower_half_distance_to_value_or_mirror(b_u, b_v),
            _lower_half_distance_to_mirror(b_u, b_u),
            _lower_half_distance_to_mirror(b_v, b_v),
        )
    else:
        a_u, a_v = float(a[0]), float(a[1])
        return min(
            _lower_half_distance_to_value_or_mirror(a_u, b_u),
            _lower_half_distance_to_value_or_mirror(a_u, b_v),
            _lower_half_distance_to_value_or_mirror(a_v, b_u),
            _lower_half_distance_to_value_or_mirror(a_v, b_v),
        )


BASE_TUPLE_SQUARED_L2_DISTANCE_METRIC = DistanceMetric.custom(
    base_tuple_squared_l2_distance, label="base-tuple cyclic squared L2"
)
BASE_TUPLE_VALUE_DISTANCE_METRIC = DistanceMetric.custom(base_tuple_value_distance, label="base-tuple cyclic value")
