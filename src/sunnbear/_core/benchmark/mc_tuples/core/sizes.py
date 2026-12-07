"""`MCTuplesSize` lists the sizes of the shipped Monte Carlo tuple set, and divides the unit square for each size.

A size of `n` tuples divides the unit square in 2 ways:

- each axis into `n` equal LHS lanes, as in Latin hypercube sampling;
- the square into `sqrt(n)` by `sqrt(n)` equal tiles.

Each size of the shipped set holds exactly 1 tuple in each of its LHS lanes, along u and along v, and exactly 1 in each
of its tiles; `MCTuplesSize.check_lhs_lanes_and_tiles` checks a size's tuples for both.

The construction gives each value an entropy of at least `MIN_ENTROPY_BITS`.
"""

import math
from enum import IntEnum
from typing import NoReturn

import numpy as np

# `MIN_ENTROPY_BITS` is the lowest entropy (`compute_entropy_bits`) that the construction leaves in any u value or v
# value, so that no short binary, decimal or rational description reproduces a value exactly; a random float64 value
# has an entropy of about 51 to 54 bits.
MIN_ENTROPY_BITS = 50


# ==================================================================================================
#  MCTuplesSize
# ==================================================================================================
class MCTuplesSize(IntEnum):
    """`MCTuplesSize` is 1 of the sizes of the shipped Monte Carlo tuple set, with its LHS lanes and tiles.

    Each size is a prefix of the next, so a smaller size's tuples are a subset of every larger size's.
    Members compare and compute as plain ints, so `MCTuplesSize(size)` both checks an int size and
    returns it as a member.

    A size of `n` tuples has:

    - `n` LHS lanes of width `1/n` along each axis; LHS lane `i` holds the values in `[i, i + 1) / n`;
    - an LHS cell where 1 LHS lane along u crosses 1 LHS lane along v;
    - `sqrt(n)` by `sqrt(n)` tiles, each where 1 of `sqrt(n)` equal tile columns along u crosses 1 of as many equal
      tile rows along v; a tile holds `sqrt(n)` by `sqrt(n)` LHS cells.

    Every size is a power of 4, so `sqrt(n)` is a whole number, each LHS lane of a size holds 4 LHS lanes of the next
    size, and each tile holds 2 by 2 tiles of the next size.

    Exactly 1 tuple in each LHS lane along each axis makes a size's tuples a Latin hypercube sample; exactly 1 tuple in
    each tile as well makes them an orthogonal sample, also called an orthogonal-array-based Latin hypercube.

    References:
        - Tang, B. (1993). Orthogonal array-based Latin hypercubes. Journal of the American Statistical Association
          88(424), 1392-1397. Its Latin hypercubes, built from an orthogonal array of strength 2 with `n = s^2` runs,
          hold exactly 1 point in each of `s` by `s` equal squares, as the tiles require; the construction of the
          shipped set does not use the paper's method. https://doi.org/10.1080/01621459.1993.10476423
    """

    SIZE_4 = 4
    SIZE_16 = 16
    SIZE_64 = 64
    SIZE_256 = 256
    SIZE_1024 = 1024

    @classmethod
    def _missing_(cls, value: object) -> NoReturn:
        """Raise `ValueError` listing the sizes, for a `value` that is not 1 of them."""
        raise ValueError(f"A Monte Carlo tuple set size must be one of {[int(size) for size in cls]} (got {value!r}).")

    # --------------------------------------------------------------------------
    #  Nesting
    # --------------------------------------------------------------------------
    @property
    def size_below(self) -> "MCTuplesSize | None":
        """Return the next smaller size, a quarter as large, which this size includes; None for the smallest size."""
        if self == min(MCTuplesSize):
            return None
        else:
            return MCTuplesSize(self // 4)

    @property
    def n_required(self) -> int:
        """Return the number of tuples that this size takes from the size below; 0 for the smallest size."""
        return 0 if self.size_below is None else int(self.size_below)

    @property
    def n_new(self) -> int:
        """Return the number of tuples that this size adds to the size below; the smallest size adds all its tuples."""
        return int(self) - self.n_required

    @classmethod
    def up_to(cls, max_size: int) -> tuple["MCTuplesSize", ...]:
        """Return every size up to `max_size`, the smallest first.

        Raises:
            ValueError: If `max_size` is not 1 of the sizes.
        """
        largest = cls(max_size)
        return tuple(size for size in cls if size <= largest)

    # --------------------------------------------------------------------------
    #  LHS lanes
    # --------------------------------------------------------------------------
    @property
    def n_lower_half_lhs_lanes(self) -> int:
        """Return the number of LHS lanes of [0, 0.5] along each axis, half of the size's LHS lanes."""
        return int(self) // 2

    @property
    def n_free_lower_half_lhs_lanes(self) -> int:
        """Return the number of LHS lanes of [0, 0.5] along each axis that the size below leaves free.

        The size below holds exactly 1 tuple in each of its own LHS lanes, and each of those spans 4 LHS lanes of
        this size, so the size below's values fill 1 of every 4 LHS lanes of this size and leave the other 3 free.

        The smallest size has no size below, so all its LHS lanes are free.
        """
        return self.n_lower_half_lhs_lanes - self.n_required // 2

    def lhs_lane_indices(self, values: np.ndarray) -> np.ndarray:
        """Return the index of each value's LHS lane; LHS lane `i` holds the values in `[i, i + 1) / size`."""
        return np.floor(values * int(self)).astype(np.int64)

    def lhs_lane_edges(self, lane_indices: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Return the lower and the upper edges of the LHS lanes in `lane_indices`.

        `lhs_lane_indices` puts a value in LHS lane `i` when it lies in `[lower, upper)` of that lane.
        """
        return lane_indices / int(self), (lane_indices + 1) / int(self)

    def lhs_sub_lane_edges(
        self, lane_indices: np.ndarray, sub_lane_indices: np.ndarray, n_sub_lanes: int
    ) -> tuple[np.ndarray, np.ndarray]:
        """Return the lower and the upper edges of sub-lane `sub_lane_indices[i]` of LHS lane `lane_indices[i]`.

        Each LHS lane is divided into `n_sub_lanes` equal sub-lanes, numbered from 0 at the lane's lower edge.

        For the last sub-lane, `(sub_lane_indices + 1) / n_sub_lanes` is exactly 1, and an LHS lane's edges and width
        are exact in float64, so the last sub-lane's upper edge equals its LHS lane's upper edge, and no sub-lane
        leaves its LHS lane.
        """
        lane_lows, lane_highs = self.lhs_lane_edges(lane_indices)
        lane_widths = lane_highs - lane_lows
        return (
            lane_lows + lane_widths * (sub_lane_indices / n_sub_lanes),
            lane_lows + lane_widths * ((sub_lane_indices + 1) / n_sub_lanes),
        )

    # --------------------------------------------------------------------------
    #  Tiles
    # --------------------------------------------------------------------------
    @property
    def n_tiles_per_axis(self) -> int:
        """Return the number of tile columns along u, which equals the number of tile rows along v: `sqrt(size)`."""
        return math.isqrt(int(self))

    def tile_indices(self, u: np.ndarray, v: np.ndarray) -> np.ndarray:
        """Return the index of each tuple's tile, `column * n_tiles_per_axis + row`.

        Tile column `column` holds the u values in `[column, column + 1) / n_tiles_per_axis`, and tile row `row` holds
        the v values in `[row, row + 1) / n_tiles_per_axis`.
        """
        columns = np.floor(u * self.n_tiles_per_axis).astype(np.int64)
        rows = np.floor(v * self.n_tiles_per_axis).astype(np.int64)
        return columns * self.n_tiles_per_axis + rows

    @property
    def lower_half_tile_indices(self) -> np.ndarray:
        """Return the indices of the size's tiles in [0, 0.5]^2, ascending."""
        lower_half = np.arange(self.n_tiles_per_axis // 2)
        return (lower_half[:, None] * self.n_tiles_per_axis + lower_half[None, :]).ravel()

    def tile_columns_and_rows(self, tile_indices: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Return the tile column and the tile row of each tile in `tile_indices`, the inverse of `tile_indices`."""
        return np.divmod(tile_indices, self.n_tiles_per_axis)

    def tile_columns_of_lhs_lanes(self, lane_indices: np.ndarray) -> np.ndarray:
        """Return the tile column that holds each LHS lane in `lane_indices`, or the tile row for a lane along v."""
        return lane_indices // (int(self) // self.n_tiles_per_axis)

    # --------------------------------------------------------------------------
    #  Check of a size's tuples
    # --------------------------------------------------------------------------
    def check_lhs_lanes_and_tiles(self, tuple_array: np.ndarray) -> None:
        """Raise `ValueError` unless each LHS lane along u, each LHS lane along v and each tile holds exactly 1 tuple.

        `tuple_array` is an `(n, 2)` array of (u, v) values in the open unit square. It passes only when `n` equals the
        size, since each of the size's LHS lanes along u needs exactly 1 tuple.
        """
        u, v = tuple_array[:, 0], tuple_array[:, 1]
        indices_per_part = {
            "LHS lanes along u": self.lhs_lane_indices(u),
            "LHS lanes along v": self.lhs_lane_indices(v),
            "Tiles": self.tile_indices(u, v),
        }
        for part, indices in indices_per_part.items():
            counts = np.bincount(indices, minlength=int(self))
            if not np.array_equal(counts, np.ones(int(self))):
                n_off = int((counts != 1).sum())
                raise ValueError(f"{part} that do not hold exactly 1 tuple: {n_off} of {int(self)}.")
