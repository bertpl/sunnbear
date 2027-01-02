"""`GoldenRatioWalk` visits every index once, and keeps the visited indices evenly spread at any point."""

import itertools

import pytest

from sunnbear._core.utils.sampling import GoldenRatioWalk


@pytest.mark.parametrize("n_items", [1, 2, 3, 6, 30, 1000])
def test_each_new_walk_visits_every_index_once(n_items):
    """Each walk starts at index 0 and visits all indices, also for so few items that walks share a step."""
    # --- act --------------------------
    walks = GoldenRatioWalk.new_walks(n_items=n_items, n_walks=8)

    # --- assert -----------------------
    assert len(walks) == 8
    for walk in walks:
        indices = list(walk)
        assert indices[0] == 0
        assert sorted(indices) == list(range(n_items))


def test_the_steps_of_new_walks_are_near_multiples_of_the_golden_ratio():
    """For 40,000 items, each step is the integer nearest to its multiple of the golden ratio, modulo 40,000, among
    those that are divisible by neither 2 nor 5."""
    # --- act --------------------------
    walks = GoldenRatioWalk.new_walks(n_items=40_000, n_walks=8)

    # --- assert -----------------------
    assert [walk.step for walk in walks] == [24_721, 9_443, 34_163, 18_887, 3_607, 28_329, 13_051, 37_771]


@pytest.mark.parametrize("n_visited", [10, 100, 1000])
def test_the_first_indices_are_spread_evenly(n_visited):
    """At any point of the first walk, no gap between neighboring visited indices is over 3 times the average gap."""
    # --- arrange ----------------------
    n_items = 1_000_003
    walk = GoldenRatioWalk.new_walks(n_items=n_items, n_walks=1)[0]

    # --- act --------------------------
    indices = sorted(itertools.islice(walk, n_visited))

    # --- assert -----------------------
    gaps = [b - a for a, b in itertools.pairwise([*indices, n_items])]
    assert max(gaps) <= 3 * n_items / n_visited


@pytest.mark.parametrize("n_items, step, message", [(0, 1, "at least 1 item"), (10, 4, "must be coprime")])
def test_a_walk_that_cannot_visit_every_index_is_rejected(n_items, step, message):
    """A walk without items, or with a step that is not coprime to their number, raises a `ValueError`."""
    with pytest.raises(ValueError, match=message):
        GoldenRatioWalk(n_items=n_items, step=step)
