"""`MCTuplesPopulation` holds a size's candidate base tuples, among which max-div picks the size's new base tuples.

A base tuple stands for its 4 tuples (`rotations`). Its u and v lie in the lower-half LHS lanes of a size, those of
[0, 0.5], so it lies in the LHS cell where 2 lower-half LHS lanes cross (`MCTuplesSize`). Each size has 1 population
per max-div solve, all in the LHS cells of the size itself:

- the cell selection's (`draw_in_free_cells`), in the free cells: the LHS cells where 2 different free lanes cross,
  inside a free tile;
- each refinement's (`draw_in_squares_around`), in a square around each new base tuple, inside the base tuple's LHS
  cell.

The cell selection's population holds the same number of candidates in every free cell, each at its own uniform random
position inside its cell. The cell selection's starting selection then takes 1 of them in each LHS cell that the caller
names (`pick_1_in_each_lhs_cell`).

A refinement's population holds each base tuple, followed by `n` candidates in a square around it. Along u and along v,
the square's side is an interval of a given width in LHS lanes, centered on the base tuple and moved inward where it
would pass an edge of the base tuple's LHS lane (`MCTuplesSize.interval_in_lhs_lane`).

Each of the 2 intervals is divided into `n` equal sub-intervals, which cross in `n` x `n` sub-cells, and the candidates
are drawn in 2 steps:

1. `sample_shifted_spread_grid_cells` picks `n` of the sub-cells, spread evenly over the square, with exactly 1 in
   each sub-interval along u and 1 in each sub-interval along v, and moves them by a random shift per square, which
   wraps around at the square's edges;
2. each candidate lies at its own uniform random position inside its sub-cell.

The `n` candidates then cover their square more evenly than `n` uniform random positions do, along each axis and in
2-D, so the refinement can pick a candidate closer to any position in the square.

Each candidate by itself is still equally likely to lie anywhere in the square, because the shift is uniform.

Every value and its mirror, 1 - value, become u values and v values of the set, so both have an entropy of at least
`MIN_ENTROPY_BITS` (`sample_high_entropy_floats`).

An LHS lane's edges are multiples of 1 / size, and every size is a power of 2, so each edge holds fewer bits than a
drawn value, and no value lands on an edge of any size's LHS lanes.
"""

from dataclasses import dataclass

import numpy as np

from sunnbear._core.benchmark.mc_tuples.core import MCTuplesSize
from sunnbear._core.utils.sampling import (
    compute_entropy_bits,
    sample_high_entropy_floats,
    sample_shifted_spread_grid_cells,
)

# `MIN_ENTROPY_BITS` is the lowest entropy (`compute_entropy_bits`) that the construction leaves in any u value or v
# value, so that no short binary, decimal or rational description reproduces a value exactly; a random float64 value
# has an entropy of about 51 to 54 bits.
MIN_ENTROPY_BITS = 50


# ==================================================================================================
#  MCTuplesPopulation
# ==================================================================================================
@dataclass(frozen=True)
class MCTuplesPopulation:
    """`MCTuplesPopulation` holds the candidate base tuples of 1 size.

    Attributes:
        u: The u value of each candidate, in the open interval (0, 0.5).
        v: The v value of each candidate, in the open interval (0, 0.5).
    """

    u: np.ndarray
    v: np.ndarray

    @property
    def base_tuple_array(self) -> np.ndarray:
        """Return the candidate base tuples as an `(n, 2)` array of (u, v) values."""
        return np.column_stack([self.u, self.v])

    def pick_1_in_each_lhs_cell(
        self, u_lane_indices: np.ndarray, v_lane_indices: np.ndarray, size: MCTuplesSize, rng: np.random.Generator
    ) -> np.ndarray:
        """Return the index of 1 random candidate in each LHS cell that the 2 lane arrays name, ascending.

        The LHS cell of `size` where LHS lane `u_lane_indices[i]` along u crosses LHS lane `v_lane_indices[i]` along v
        must hold at least 1 candidate.
        """
        # A cell's id is unique among the cells of `size`, so that sorting the ids groups the candidates by cell.
        cell_ids = size.lhs_lane_indices(self.u) * int(size) + size.lhs_lane_indices(self.v)
        order = np.argsort(cell_ids, kind="stable")
        sorted_cell_ids = cell_ids[order]
        wanted_cell_ids = u_lane_indices * int(size) + v_lane_indices
        starts = np.searchsorted(sorted_cell_ids, wanted_cell_ids, side="left")
        ends = np.searchsorted(sorted_cell_ids, wanted_cell_ids, side="right")
        return np.sort(order[starts + rng.integers(ends - starts)])

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _draw_values_in_intervals(lows: np.ndarray, highs: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        """Return 1 uniform random value inside each open interval `(lows[i], highs[i])`.

        Each value and its mirror, 1 - value, have an entropy of at least `MIN_ENTROPY_BITS`.
        """
        values = sample_high_entropy_floats(lows, highs, min_entropy_bits=MIN_ENTROPY_BITS, rng=rng)
        to_check = np.arange(values.size)
        while to_check.size > 0:
            has_low_entropy_mirror = np.array(
                [compute_entropy_bits(1.0 - float(values[i])) < MIN_ENTROPY_BITS for i in to_check.tolist()], dtype=bool
            )
            to_check = to_check[has_low_entropy_mirror]
            values[to_check] = sample_high_entropy_floats(
                lows[to_check], highs[to_check], min_entropy_bits=MIN_ENTROPY_BITS, rng=rng
            )
        return values

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def draw_1_in_each_lhs_cell(
        cls, u_lane_indices: np.ndarray, v_lane_indices: np.ndarray, size: MCTuplesSize, rng: np.random.Generator
    ) -> "MCTuplesPopulation":
        """Return 1 candidate at a uniform random position inside each LHS cell of `size` that the 2 lane arrays name.

        Candidate `i` lies in the LHS cell of LHS lane `u_lane_indices[i]` along u and LHS lane `v_lane_indices[i]`
        along v.
        """
        return cls(
            u=cls._draw_values_in_intervals(*size.lhs_lane_edges(u_lane_indices), rng),
            v=cls._draw_values_in_intervals(*size.lhs_lane_edges(v_lane_indices), rng),
        )

    @classmethod
    def draw_in_free_cells(
        cls,
        n_candidates_per_free_cell: int,
        free_lanes: np.ndarray,
        free_tiles: np.ndarray,
        size: MCTuplesSize,
        rng: np.random.Generator,
    ) -> "MCTuplesPopulation":
        """Draw `n_candidates_per_free_cell` candidates inside every free cell of `size`.

        `free_lanes` are LHS lanes of `size`, and `free_tiles` are tiles of `size`. A free cell is an LHS cell where 2
        different free lanes cross, inside a free tile.

        The candidates of a free cell are consecutive, and the free cells are ordered by their lane along u, then by
        their lane along v.
        """
        u_lanes, v_lanes = (lanes.ravel() for lanes in np.meshgrid(free_lanes, free_lanes, indexing="ij"))
        is_free_cell = (u_lanes != v_lanes) & np.isin(size.tile_indices_of_lhs_cells(u_lanes, v_lanes), free_tiles)
        return cls.draw_1_in_each_lhs_cell(
            np.repeat(u_lanes[is_free_cell], n_candidates_per_free_cell),
            np.repeat(v_lanes[is_free_cell], n_candidates_per_free_cell),
            size,
            rng,
        )

    @classmethod
    def draw_in_squares_around(
        cls,
        base_tuple_array: np.ndarray,
        n_candidates_per_base_tuple: int,
        square_width_in_lanes: float,
        size: MCTuplesSize,
        rng: np.random.Generator,
    ) -> "MCTuplesPopulation":
        """Return each base tuple of `base_tuple_array`, followed by candidates spread over a square around it.

        Candidate `i * (n_candidates_per_base_tuple + 1)` is the base tuple `i` itself.

        The `n_candidates_per_base_tuple` candidates up to the next base tuple lie in the square of base tuple `i`,
        spread evenly over it; along each axis, the square is the interval that `MCTuplesSize.interval_in_lhs_lane`
        returns at a width of `square_width_in_lanes` LHS lanes of `size`:

        - the square's intervals along u and along v are each divided into `n_candidates_per_base_tuple` equal
          sub-intervals;
        - each sub-interval along u and each sub-interval along v holds exactly 1 candidate;
        - each candidate lies at a uniform random position inside the sub-cell where its 2 sub-intervals cross.
        """
        n_base_tuples = base_tuple_array.shape[0]
        n_sub_intervals = n_candidates_per_base_tuple
        sub_cells = sample_shifted_spread_grid_cells(
            n_samples=n_base_tuples, n_selected=n_sub_intervals, shape=(n_sub_intervals, n_sub_intervals), rng=rng
        )
        values_per_axis = []
        for axis in range(2):
            values = base_tuple_array[:, axis]
            square_lows, square_highs = size.interval_in_lhs_lane(values, square_width_in_lanes)
            sub_interval_indices = sub_cells[:, :, axis]
            lows, highs = (
                square_lows[:, None] + (square_highs - square_lows)[:, None] * (indices / n_sub_intervals)
                for indices in (sub_interval_indices, sub_interval_indices + 1)
            )
            # A square's edges, unlike an LHS lane's, need not be exact in float64, so the last sub-interval along each
            # axis takes the square's upper edge as its own, and no candidate leaves the square.
            highs = np.where(sub_interval_indices == n_sub_intervals - 1, square_highs[:, None], highs)
            drawn_values = cls._draw_values_in_intervals(lows.ravel(), highs.ravel(), rng)
            values_per_axis.append(np.column_stack([values, drawn_values.reshape(n_base_tuples, -1)]).ravel())
        return cls(u=values_per_axis[0], v=values_per_axis[1])
