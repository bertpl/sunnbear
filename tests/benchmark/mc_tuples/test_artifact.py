"""The `mc_tuples` artifact round-trips through its CSV file, and `load_mc_tuples(size)` returns the shipped sets."""

import math

import numpy as np
import pytest

from sunnbear._core.artifacts import ArtifactError
from sunnbear._core.benchmark.mc_tuples import (
    MIN_ENTROPY_BITS,
    MCTuples,
    MCTuplesDeclaration,
    MCTuplesSize,
    load_mc_tuples,
)


def test_the_csv_file_reads_back_every_value_exactly():
    """Every value written to the CSV file, behind the header `u,v`, reads back as the same float64."""
    # --- arrange ----------------------
    tuples = MCTuples(np.random.default_rng(7).random(5) * 0.9 + 0.05, [0.1, 0.2, 1 / 3, 0.5, 0.123456789012345678])

    # --- act --------------------------
    files = MCTuplesDeclaration.to_files(tuples)
    read_back = MCTuplesDeclaration.from_files(files)

    # --- assert -----------------------
    assert files["mc_tuples.csv"].startswith(b"u,v\n")
    assert read_back.u.tolist() == tuples.u.tolist()
    assert read_back.v.tolist() == tuples.v.tolist()


def test_a_csv_file_without_the_header_is_refused():
    """A CSV file that does not start with `u,v` raises an `ArtifactError`."""
    with pytest.raises(ArtifactError, match="starts with"):
        MCTuplesDeclaration.from_files({"mc_tuples.csv": b"x,y\n0.1,0.2\n"})


@pytest.mark.parametrize("size", MCTuplesSize)
def test_load_mc_tuples_returns_a_prefix_of_the_shipped_set(size):
    """Each size is the start of the full shipped set."""
    # --- act --------------------------
    tuples = load_mc_tuples(size)

    # --- assert -----------------------
    full = load_mc_tuples(max(MCTuplesSize))
    assert tuples.size == size
    assert tuples.u.tolist() == full.u[:size].tolist()
    assert tuples.v.tolist() == full.v[:size].tolist()


@pytest.mark.parametrize("size", MCTuplesSize)
def test_each_shipped_size_has_means_of_exactly_0_5(size):
    """Each shipped size's mean u and mean v round to exactly 0.5.

    Each value pairs with its mirror 1 - value, so the exact sum of a size's values differs from size / 2 by far less
    than half a float step; `math.fsum` rounds only that exact sum, so the mean rounds to 0.5.
    """
    # --- act --------------------------
    tuples = load_mc_tuples(size)

    # --- assert -----------------------
    assert [math.fsum(values) / size for values in (tuples.u, tuples.v)] == [0.5, 0.5]


@pytest.mark.parametrize("size", MCTuplesSize)
def test_each_shipped_size_holds_exactly_1_tuple_per_lhs_lane_and_per_tile(size):
    """Each shipped size holds exactly 1 tuple in each of its LHS lanes, along u and along v, and in each of its tiles
    (`MCTuplesSize.check_lhs_lanes_and_tiles`)."""
    # --- act / assert -----------------
    size.check_lhs_lanes_and_tiles(load_mc_tuples(size).tuple_array)


@pytest.mark.parametrize("size", MCTuplesSize)
def test_each_shipped_size_has_the_same_set_of_u_values_as_of_v_values(size):
    """Each shipped size's u values and v values are the same set, bit for bit.

    Rotating every tuple (u, v), as a point in the unit square, by 90 degrees clockwise around (0.5, 0.5) maps the
    shipped set onto itself. That rotation maps (u, v) to (v, 1 - u), so each tuple's v value is the u value of a
    tuple in the set.
    """
    # --- act --------------------------
    tuples = load_mc_tuples(size)

    # --- assert -----------------------
    assert np.sort(tuples.u).tolist() == np.sort(tuples.v).tolist()


def test_every_shipped_value_has_at_least_min_entropy_bits():
    """Every u value and v value of the shipped set has an entropy of at least `MIN_ENTROPY_BITS`."""
    # --- act --------------------------
    entropy_stats = load_mc_tuples(max(MCTuplesSize)).entropy_stats()

    # --- assert -----------------------
    assert min(entropy_stats.min_entropy_bits_u, entropy_stats.min_entropy_bits_v) >= MIN_ENTROPY_BITS


def test_load_mc_tuples_rejects_an_unsupported_size():
    """A size that is not one of the shipped sizes raises a `ValueError` listing them."""
    with pytest.raises(ValueError, match=r"one of \[4, 16, 64, 256, 1024\]"):
        load_mc_tuples(100)
