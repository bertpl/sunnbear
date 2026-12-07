"""`MCTuplesPopulation` holds a size's candidate base tuples, among which max-div picks the size's new base tuples.

A base tuple stands for its 4 tuples (`rotations`). Its u and v lie in the lower-half LHS lanes of a size, those of
[0, 0.5], so it lies in the LHS cell where 2 lower-half LHS lanes cross (`MCTuplesSize`). Each size has 2 populations,
1 per max-div solve:

- the selection's (`draw_in_off_diagonal_cells`), in the LHS cells of the size itself;
- the refinement's (`draw_in_lhs_cells_of`), in the LHS cells of the largest size.

The selection's population is drawn in 3 steps:

1. `spread_evenly_over_grid` picks each candidate's LHS cell at random on the grid whose rows and columns are the given
   LHS lanes, so that every lane and every LHS cell holds the same number of candidates, give or take 1; the
   candidates in diagonal cells, whose u and v share an LHS lane, are then dropped;
2. each candidate lies at its own uniform random position inside its LHS cell;
3. the candidates outside the given tiles are dropped.

The selection's starting selection then takes 1 candidate in each of a list of LHS cells, and draws a new candidate in
a cell where the population holds none (`pick_or_draw_in_lhs_cells`).

The refinement's population lies only in the LHS cells of given base tuples: each base tuple comes first, followed by
`n_random_candidates_per_cell` candidates inside its LHS cell.

With `n` such candidates, the cell's LHS lane along u and its LHS lane along v are each divided into `n` equal
sub-lanes, which cross in `n` x `n` sub-cells, and the candidates are drawn in 2 steps:

1. `sample_shifted_spread_grid_cells` picks `n` of the sub-cells, spread evenly over the LHS cell, with exactly 1 in
   each sub-lane along u and 1 in each sub-lane along v, and moves them by a random shift per LHS cell, which wraps
   around at the cell's edges;
2. each candidate lies at its own uniform random position inside its sub-cell.

The `n` candidates then cover their LHS cell more evenly than `n` uniform random positions do, along each axis and in
2-D, so every position in the cell has a candidate closer to it, which the refinement solve can pick.

Each candidate by itself is still equally likely to lie anywhere in the cell, because the shift is uniform.

Every value and its mirror, 1 - value, become u values and v values of the set, so both have an entropy of at least
`MIN_ENTROPY_BITS` (`sample_high_entropy_floats`).

An LHS lane's edges are multiples of 1 / size, and every size is a power of 2, so each edge holds fewer bits than a
drawn value, and no value lands on an edge of any size's LHS lanes.
"""

from dataclasses import dataclass

import numpy as np

from sunnbear._core.benchmark.mc_tuples.core import MIN_ENTROPY_BITS, MCTuplesSize
from sunnbear._core.utils.sampling import (
    compute_entropy_bits,
    sample_high_entropy_floats,
    sample_shifted_spread_grid_cells,
    spread_evenly_over_grid,
)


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

    def pick_or_draw_in_lhs_cells(
        self, u_lane_indices: np.ndarray, v_lane_indices: np.ndarray, size: MCTuplesSize, rng: np.random.Generator
    ) -> tuple["MCTuplesPopulation", np.ndarray]:
        """Return this population, extended where needed, and 1 candidate in each LHS cell that the 2 lane arrays name.

        The LHS cell of `size` where LHS lane `u_lane_indices[i]` along u crosses LHS lane `v_lane_indices[i]` along v
        takes a random candidate of this population inside it, or, when this population holds none there, a new
        candidate drawn inside it and appended to the population.

        Returns:
            The extended population, and the picked candidates as indices into it, ascending.
        """
        # A cell's id is unique among the cells of `size`, so that sorting the ids groups the candidates by cell.
        cell_ids = size.lhs_lane_indices(self.u) * int(size) + size.lhs_lane_indices(self.v)
        order = np.argsort(cell_ids, kind="stable")
        sorted_cell_ids = cell_ids[order]
        wanted_cell_ids = u_lane_indices * int(size) + v_lane_indices
        starts = np.searchsorted(sorted_cell_ids, wanted_cell_ids, side="left")
        ends = np.searchsorted(sorted_cell_ids, wanted_cell_ids, side="right")
        has_candidate = ends > starts
        picked = np.empty(wanted_cell_ids.size, dtype=np.int64)
        picked[has_candidate] = order[starts[has_candidate] + rng.integers(ends[has_candidate] - starts[has_candidate])]
        drawn = self.draw_1_in_each_lhs_cell(u_lane_indices[~has_candidate], v_lane_indices[~has_candidate], size, rng)
        picked[~has_candidate] = self.u.size + np.arange(drawn.u.size)
        extended = MCTuplesPopulation(u=np.concatenate([self.u, drawn.u]), v=np.concatenate([self.v, drawn.v]))
        return extended, np.sort(picked)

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
    def draw_in_off_diagonal_cells(
        cls,
        n_population: int,
        free_lanes: np.ndarray,
        free_tiles: np.ndarray,
        size: MCTuplesSize,
        rng: np.random.Generator,
    ) -> "MCTuplesPopulation":
        """Draw candidates over the off-diagonal LHS cells of `free_lanes`, and keep those that lie in `free_tiles`.

        `free_lanes` are LHS lanes of `size`, and `free_tiles` are tiles of `size`. `n_population` candidates are spread
        evenly over all LHS cells of the grid of `free_lanes`, the diagonal included; those in a diagonal cell are then
        dropped, about `n_population / free_lanes.size` of them, and so are those outside `free_tiles`.
        """
        cells = np.fromiter(
            spread_evenly_over_grid(n_population, free_lanes.size, free_lanes.size, rng),
            dtype=np.dtype((np.int64, 2)),
            count=n_population,
        )
        cells = cells[cells[:, 0] != cells[:, 1]]
        population = cls.draw_1_in_each_lhs_cell(free_lanes[cells[:, 0]], free_lanes[cells[:, 1]], size, rng)
        is_in_free_tile = np.isin(size.tile_indices(population.u, population.v), free_tiles)
        return cls(u=population.u[is_in_free_tile], v=population.v[is_in_free_tile])

    @classmethod
    def draw_in_lhs_cells_of(
        cls,
        base_tuple_array: np.ndarray,
        n_random_candidates_per_cell: int,
        size: MCTuplesSize,
        rng: np.random.Generator,
    ) -> "MCTuplesPopulation":
        """Return each base tuple of `base_tuple_array`, followed by candidates spread over its LHS cell of `size`.

        Candidate `i * (n_random_candidates_per_cell + 1)` is the base tuple `i` itself. The
        `n_random_candidates_per_cell` candidates up to the next base tuple lie in the LHS cell of `size` of base tuple
        `i`: that cell's LHS lanes along u and v are each divided into `n_random_candidates_per_cell` equal sub-lanes,
        each sub-lane along u and each sub-lane along v holds exactly 1 candidate, and each candidate lies at a uniform
        random position inside the sub-cell where its 2 sub-lanes cross.
        """
        n_base_tuples = base_tuple_array.shape[0]
        n_sub_lanes = n_random_candidates_per_cell
        sub_cells = sample_shifted_spread_grid_cells(
            n_samples=n_base_tuples, n_selected=n_sub_lanes, shape=(n_sub_lanes, n_sub_lanes), rng=rng
        )
        values_per_axis = []
        for axis in range(2):
            values = base_tuple_array[:, axis]
            lane_lows, lane_highs = size.lhs_lane_edges(np.repeat(size.lhs_lane_indices(values), n_sub_lanes))
            sub_lane_indices = sub_cells[:, :, axis].ravel()
            # The last sub-lane's upper fraction is exactly 1, and an LHS lane's edges and width are exact in
            # float64, so the last sub-lane ends exactly on the lane's upper edge, and no value leaves its LHS lane.
            lows = lane_lows + (lane_highs - lane_lows) * (sub_lane_indices / n_sub_lanes)
            highs = lane_lows + (lane_highs - lane_lows) * ((sub_lane_indices + 1) / n_sub_lanes)
            random_values = cls._draw_values_in_intervals(lows, highs, rng)
            values_per_axis.append(np.column_stack([values, random_values.reshape(n_base_tuples, -1)]).ravel())
        return cls(u=values_per_axis[0], v=values_per_axis[1])
