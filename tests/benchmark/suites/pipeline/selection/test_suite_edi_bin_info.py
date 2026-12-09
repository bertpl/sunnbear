"""These tests check `SuiteEdiBinInfo`, which holds the EDI bins of 1 suite:

- only the bins that cannot fill their quota merge, in pairs fixed by position, tier by tier;
- the ranges that share a quota hold every bin once, merged or single;
- `SuiteEdiBinInfo` counts, per difficulty tier, the bins without a candidate and those without a test problem;
- a `SuiteEdiBinInfo` without test problem counts refuses to count the bins without a test problem;
- a suite size that gives a tier a number of bins that is no power of 2 is refused;
- bins read back from their JSON values equal the original.
"""

import numpy as np
import pytest

from sunnbear._core.benchmark.suites.pipeline.selection import DifficultyTier, SuiteEdiBinInfo
from tests.benchmark.suites.pipeline.example_states import EXAMPLE_EDI_BIN_MAPPING, example_edis_per_bin

_EDI_BIN_MAPPING = EXAMPLE_EDI_BIN_MAPPING
A, B, C, D = DifficultyTier


def _bins_of_pool(pool_edis: np.ndarray, *, suite_size: int) -> SuiteEdiBinInfo:
    """Return the bins of a suite of `suite_size` for a pool with the EDIs `pool_edis`, under the example mapping."""
    return SuiteEdiBinInfo.from_pool_bin_indices(
        suite_size=suite_size,
        pool_bin_indices=_EDI_BIN_MAPPING.compute_bin_indices(pool_edis, suite_size=suite_size),
    )


@pytest.mark.parametrize(
    "tier_a_counts, tier_a_merged_bin_ranges_expected",
    [
        pytest.param([1, 1, 1, 1, 1, 1, 1, 1], [], id="every_bin_filled"),
        pytest.param([0, 0, 1, 5, 1, 1, 1, 1], [(0, 4)], id="2_bins_without_candidate_merge_4"),
        pytest.param([0, 2, 1, 1, 1, 1, 1, 1], [(0, 2)], id="pair_neighbor_fills_the_quota"),
        pytest.param([2, 1, 0, 1, 1, 1, 1, 1], [(0, 4)], id="spare_candidate_in_the_neighboring_pair"),
        pytest.param([1, 1, 1, 1, 1, 1, 1, 0], [(0, 8)], id="too_few_candidates_in_the_tier"),
        pytest.param([0, 3, 1, 1, 1, 0, 2, 1], [(0, 2), (4, 8)], id="2_merged_bins"),
    ],
)
def test_only_the_bins_that_cannot_fill_their_quota_merge(tier_a_counts, tier_a_merged_bin_ranges_expected):
    """In a suite of 32, tier A holds 8 bins. A bin without a candidate merges with the other bin of its pair, and the
    merged bin merges again while it holds fewer candidates than its quota; the other tiers, with 1 candidate per bin,
    merge nothing."""
    # --- arrange ----------------------
    pool_edis = example_edis_per_bin(tier_a_counts + [1] * 24, suite_size=32)

    # --- act --------------------------
    edi_bin_info = _bins_of_pool(pool_edis, suite_size=32)

    # --- assert -----------------------
    assert edi_bin_info.n_candidates_per_bin == tuple(tier_a_counts + [1] * 24)
    assert list(edi_bin_info.merged_bin_ranges) == tier_a_merged_bin_ranges_expected
    assert edi_bin_info.n_test_problems_per_bin is None


def test_no_merged_bin_crosses_into_another_tier():
    """In a suite of 16, tier A has no candidate and tier B has 3 per bin: all 4 bins of A form 1 merged bin, and no
    bin of B joins it."""
    # --- arrange ----------------------
    pool_edis = example_edis_per_bin([0] * 4 + [3] * 4 + [1] * 8, suite_size=16)

    # --- act --------------------------
    edi_bin_info = _bins_of_pool(pool_edis, suite_size=16)

    # --- assert -----------------------
    assert edi_bin_info.merged_bin_ranges == ((0, 4),)
    assert edi_bin_info.list_bin_ranges_per_quota() == [(0, 4), *((idx, idx + 1) for idx in range(4, 16))]


def test_the_bins_count_the_bins_without_a_candidate_and_without_a_test_problem_per_tier():
    """In a suite of 16, the pool leaves 2 bins of A and 1 of D without a candidate; the suite's test problems leave
    those 3 bins and 1 more bin of C without a test problem. Bins without test problem counts refuse to count the
    bins without a test problem."""
    # --- arrange ----------------------
    pool_counts = [0, 0, 3, 3, 1, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1, 0]
    suite_counts = [0, 0, 2, 2, 1, 1, 1, 1, 2, 1, 1, 0, 1, 1, 2, 0]
    edi_bin_info = _bins_of_pool(example_edis_per_bin(pool_counts, suite_size=16), suite_size=16)

    # --- act --------------------------
    edi_bin_info_with_suite = edi_bin_info.with_n_test_problems_per_bin(
        _EDI_BIN_MAPPING.compute_bin_indices(example_edis_per_bin(suite_counts, suite_size=16), suite_size=16)
    )

    # --- assert -----------------------
    assert edi_bin_info_with_suite.n_test_problems_per_bin == tuple(suite_counts)
    assert edi_bin_info_with_suite.count_bins_without_candidate_per_tier() == {A: 2, B: 0, C: 0, D: 1}
    assert edi_bin_info_with_suite.count_bins_without_test_problem_per_tier() == {A: 2, B: 0, C: 1, D: 1}
    with pytest.raises(ValueError, match=r"^These bins hold no test problem counts"):
        edi_bin_info.count_bins_without_test_problem_per_tier()


def test_a_suite_size_whose_tiers_hold_no_power_of_2_of_bins_is_refused():
    """A suite of 24, which gives each tier 6 bins that do not halve down to single bins, is refused."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"^Each difficulty tier needs a power of 2 of bins; a suite of 24 gives"):
        _bins_of_pool(np.array([5.0, 50.0]), suite_size=24)


@pytest.mark.parametrize("n_test_problems_per_bin", [None, (1, 1, 1, 1, 0, 2, 1, 1)])
def test_bins_read_back_from_their_json_values_equal_the_original(n_test_problems_per_bin):
    """`from_json_values` rebuilds the bins from the output of `to_json_values`, with and without test problem
    counts."""
    # --- arrange ----------------------
    edi_bin_info = SuiteEdiBinInfo(
        suite_size=8,
        merged_bin_ranges=((4, 6),),
        n_candidates_per_bin=(2, 1, 1, 1, 0, 3, 1, 1),
        n_test_problems_per_bin=n_test_problems_per_bin,
    )

    # --- act / assert -----------------
    assert SuiteEdiBinInfo.from_json_values(edi_bin_info.to_json_values()) == edi_bin_info
