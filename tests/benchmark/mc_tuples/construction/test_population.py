"""`MCTuplesPopulation` draws its 3 kinds of candidates:

- `draw_1_in_each_lhs_cell` draws 1 candidate inside each given LHS cell;
- `draw_in_free_cells` draws the same number of candidates inside every free cell: an LHS cell where 2 different free
  lanes cross, inside a free tile;
- `draw_in_squares_around` draws its candidates inside a square around each given base tuple, 1 in each sub-interval of
  the square along u and along v;

and every value of all 3, and its mirror, has an entropy of at least `MIN_ENTROPY_BITS`. `pick_1_in_each_lhs_cell`
picks 1 candidate in each given LHS cell.
"""

import numpy as np
import pytest

from sunnbear._core.benchmark.mc_tuples import MIN_ENTROPY_BITS, MCTuplesSize
from sunnbear._core.benchmark.mc_tuples.construction.population import MCTuplesPopulation
from sunnbear._core.utils.sampling import compute_entropy_bits

_SIZE = MCTuplesSize.SIZE_256

# The free lower-half LHS lanes of size 256 are every 2nd lane of [0, 0.5], which gives 64 x 64 LHS cells, 64 of them
# on the diagonal.
_FREE_LANES = np.arange(0, _SIZE.n_lower_half_lhs_lanes, 2)

# Every lower-half tile of size 256 (8 x 8 tiles of 16 x 16 LHS cells each) is free.
_ALL_LOWER_HALF_TILES = _SIZE.lower_half_tile_indices

# Each of the 3 base tuples of size 1024 lies at a known position in its LHS cell.
_BASE_TUPLE_ARRAY = np.array([[3.5, 400.25], [10.75, 2.5], [511.5, 255.9]]) / 1024


def _cell_counts(population: MCTuplesPopulation, size: MCTuplesSize) -> np.ndarray:
    """Return the number of candidates in each LHS cell of `size`, as a `(size, size)` array indexed by lane."""
    counts = np.zeros((int(size), int(size)), dtype=np.int64)
    np.add.at(counts, (size.lhs_lane_indices(population.u), size.lhs_lane_indices(population.v)), 1)
    return counts


# ==================================================================================================
#  draw_1_in_each_lhs_cell and pick_1_in_each_lhs_cell
# ==================================================================================================
def test_draw_1_in_each_lhs_cell_draws_1_candidate_inside_each_given_cell():
    """Each candidate lies inside the LHS cell of size 64 that its pair of lanes names."""
    # --- arrange ----------------------
    u_lanes, v_lanes = np.array([0, 5, 31, 5]), np.array([31, 2, 0, 2])

    # --- act --------------------------
    population = MCTuplesPopulation.draw_1_in_each_lhs_cell(
        u_lanes, v_lanes, MCTuplesSize.SIZE_64, np.random.default_rng(4)
    )

    # --- assert -----------------------
    assert MCTuplesSize.SIZE_64.lhs_lane_indices(population.u).tolist() == u_lanes.tolist()
    assert MCTuplesSize.SIZE_64.lhs_lane_indices(population.v).tolist() == v_lanes.tolist()
    assert population.u[1] != population.u[3]  # 2 candidates in 1 cell lie at different positions


def test_pick_1_in_each_lhs_cell_picks_a_candidate_inside_each_cell():
    """Of 2 LHS cells of size 16, the first holds 2 of the population's 3 candidates and the second 1: each cell gets 1
    of its own candidates, and the picked candidates come back ascending."""
    # --- arrange ----------------------
    population = MCTuplesPopulation(u=np.array([0.45, 0.11, 0.12]), v=np.array([0.01, 0.41, 0.42]))

    # --- act --------------------------
    picked = population.pick_1_in_each_lhs_cell(
        np.array([1, 7]), np.array([6, 0]), MCTuplesSize.SIZE_16, np.random.default_rng(8)
    )

    # --- assert -----------------------
    assert picked[0] == 0
    assert picked[1] in (1, 2)


# ==================================================================================================
#  draw_in_free_cells
# ==================================================================================================
@pytest.mark.parametrize("n_candidates_per_free_cell", [1, 3])
def test_draw_in_free_cells_draws_the_given_number_in_every_off_diagonal_cell_of_the_free_lanes(
    n_candidates_per_free_cell,
):
    """With every lower-half tile free, every off-diagonal LHS cell of the free lanes holds the given number of
    candidates, and no diagonal cell and no other lane holds any; each candidate lies in the open interval (0, 0.5)."""
    # --- act --------------------------
    population = MCTuplesPopulation.draw_in_free_cells(
        n_candidates_per_free_cell, _FREE_LANES, _ALL_LOWER_HALF_TILES, _SIZE, np.random.default_rng(1)
    )

    # --- assert -----------------------
    counts = _cell_counts(population, _SIZE)
    free_cells = counts[np.ix_(_FREE_LANES, _FREE_LANES)]
    is_off_diagonal = ~np.eye(_FREE_LANES.size, dtype=bool)
    assert np.all(free_cells[is_off_diagonal] == n_candidates_per_free_cell)
    assert free_cells[is_off_diagonal].sum() == counts.sum() == population.u.size
    for values in (population.u, population.v):
        assert np.all((values > 0) & (values < 0.5))


def test_draw_in_free_cells_keeps_to_the_free_tiles():
    """With only 2 of the 64 lower-half tiles free, every candidate lies in 1 of them, and each holds as many candidates
    as it has off-diagonal LHS cells of the free lanes: 8 x 8 in an off-diagonal tile, 8 x 8 - 8 in a diagonal tile."""
    # --- arrange ----------------------
    free_tiles = np.array([0, 16 * 7 + 3])

    # --- act --------------------------
    population = MCTuplesPopulation.draw_in_free_cells(1, _FREE_LANES, free_tiles, _SIZE, np.random.default_rng(1))

    # --- assert -----------------------
    tiles, counts = np.unique(_SIZE.tile_indices(population.u, population.v), return_counts=True)
    assert tiles.tolist() == free_tiles.tolist()
    assert counts.tolist() == [8 * 8 - 8, 8 * 8]


# ==================================================================================================
#  draw_in_squares_around
# ==================================================================================================
@pytest.mark.parametrize("square_width_in_lanes", [1.0, 0.125])
def test_draw_in_squares_around_puts_each_base_tuple_first_and_its_candidates_inside_its_square(square_width_in_lanes):
    """Each of the 3 base tuples is followed by its 5 candidates, which all lie at distinct positions inside the square
    that `MCTuplesSize.interval_in_lhs_lane` gives around it, and so inside its LHS cell of size 1024."""
    # --- arrange ----------------------
    size = MCTuplesSize.SIZE_1024

    # --- act --------------------------
    population = MCTuplesPopulation.draw_in_squares_around(
        _BASE_TUPLE_ARRAY, 5, square_width_in_lanes, size, np.random.default_rng(2)
    )

    # --- assert -----------------------
    assert population.u.size == 18
    assert np.array_equal(population.base_tuple_array[::6], _BASE_TUPLE_ARRAY)
    for values, column in ((population.u, 0), (population.v, 1)):
        lows, highs = size.interval_in_lhs_lane(_BASE_TUPLE_ARRAY[:, column], square_width_in_lanes)
        candidates = values.reshape(3, 6)[:, 1:]
        assert np.all((candidates > lows[:, None]) & (candidates < highs[:, None]))
        assert np.unique(values).size == 18


def _sub_interval_indices_of_candidates(
    population: MCTuplesPopulation, n_base_tuples: int, n_sub_intervals: int, square_width_in_lanes: float
) -> np.ndarray:
    """Return the index of the sub-interval along u and along v of each drawn candidate of `draw_in_squares_around`.

    The squares lie in LHS cells of size 1024, and each holds `n_sub_intervals` candidates. Row `i` of the
    `(n_base_tuples, n_sub_intervals, 2)` array holds the candidates of base tuple `i`, without the base tuple itself.
    """
    base_tuples_and_candidates = population.base_tuple_array.reshape(n_base_tuples, n_sub_intervals + 1, 2)
    indices = np.empty((n_base_tuples, n_sub_intervals, 2), dtype=np.int64)
    for axis in range(2):
        lows, highs = MCTuplesSize.SIZE_1024.interval_in_lhs_lane(
            base_tuples_and_candidates[:, 0, axis], square_width_in_lanes
        )
        positions = (base_tuples_and_candidates[:, 1:, axis] - lows[:, None]) / (highs - lows)[:, None]
        indices[:, :, axis] = np.floor(positions * n_sub_intervals).astype(np.int64)
    return indices


@pytest.mark.parametrize("n_sub_intervals", [1, 5, 16])
@pytest.mark.parametrize("square_width_in_lanes", [1.0, 0.125])
def test_draw_in_squares_around_draws_1_candidate_in_each_sub_interval_of_a_square(
    n_sub_intervals, square_width_in_lanes
):
    """With `n` candidates per base tuple, each of the square's `n` sub-intervals along u holds exactly 1 of them, and
    so does each of its `n` sub-intervals along v; `n` is `n_sub_intervals`."""
    # --- act --------------------------
    population = MCTuplesPopulation.draw_in_squares_around(
        _BASE_TUPLE_ARRAY, n_sub_intervals, square_width_in_lanes, MCTuplesSize.SIZE_1024, np.random.default_rng(2)
    )

    # --- assert -----------------------
    sub_interval_indices = _sub_interval_indices_of_candidates(population, 3, n_sub_intervals, square_width_in_lanes)
    expected_indices = np.broadcast_to(np.arange(n_sub_intervals)[None, :, None], (3, n_sub_intervals, 2))
    assert np.array_equal(np.sort(sub_interval_indices, axis=1), expected_indices)


def test_draw_in_squares_around_gives_each_square_its_own_sub_cells():
    """The 2 squares, with 16 candidates each, hold their candidates in different sub-cells, because each square takes
    its own random shift."""
    # --- act --------------------------
    population = MCTuplesPopulation.draw_in_squares_around(
        _BASE_TUPLE_ARRAY[:2], 16, 1.0, MCTuplesSize.SIZE_1024, np.random.default_rng(2)
    )

    # --- assert -----------------------
    sub_interval_indices = _sub_interval_indices_of_candidates(population, 2, 16, 1.0)
    sub_cells_per_square = [set(map(tuple, sub_interval_indices[i].tolist())) for i in range(2)]
    assert sub_cells_per_square[0] != sub_cells_per_square[1]


# ==================================================================================================
#  Values of every population
# ==================================================================================================
def test_every_drawn_value_and_its_mirror_have_at_least_min_entropy_bits():
    """Every value that the populations draw has an entropy of at least `MIN_ENTROPY_BITS`, and so does its mirror
    1 - value, which the set also holds; drawn at random, about 1 mirror in 5 has a lower entropy."""
    # --- arrange ----------------------
    rng = np.random.default_rng(3)

    # --- act --------------------------
    in_free_cells = MCTuplesPopulation.draw_in_free_cells(1, _FREE_LANES, _ALL_LOWER_HALF_TILES, _SIZE, rng)
    in_squares = MCTuplesPopulation.draw_in_squares_around(
        _BASE_TUPLE_ARRAY[:2], 500, 0.125, MCTuplesSize.SIZE_1024, rng
    )

    # --- assert -----------------------
    drawn_values = np.concatenate(
        [in_free_cells.u, in_free_cells.v, np.delete(in_squares.base_tuple_array, np.s_[::501], axis=0).ravel()]
    )
    assert drawn_values.size == 2 * in_free_cells.u.size + 2000
    assert min(compute_entropy_bits(float(value)) for value in drawn_values) >= MIN_ENTROPY_BITS
    assert min(compute_entropy_bits(1.0 - float(value)) for value in drawn_values) >= MIN_ENTROPY_BITS


def test_every_drawn_value_lies_in_the_lower_half_of_the_unit_interval():
    """Every value that `MCTuplesPopulation` draws lies in (0, 0.5), the range for which the distance functions are
    written."""
    # --- arrange ----------------------
    rng = np.random.default_rng(4)

    # --- act --------------------------
    in_free_cells = MCTuplesPopulation.draw_in_free_cells(1, _FREE_LANES, _ALL_LOWER_HALF_TILES, _SIZE, rng)
    in_squares = MCTuplesPopulation.draw_in_squares_around(_BASE_TUPLE_ARRAY[:2], 500, 1.0, MCTuplesSize.SIZE_1024, rng)

    # --- assert -----------------------
    drawn_values = np.concatenate([in_free_cells.base_tuple_array.ravel(), in_squares.base_tuple_array.ravel()])
    assert ((drawn_values > 0.0) & (drawn_values < 0.5)).all()
