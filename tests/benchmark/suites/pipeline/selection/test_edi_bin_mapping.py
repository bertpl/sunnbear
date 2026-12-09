"""These tests check `EdiBinMapping`, which gives the EDI bins of a pipeline run's suites:

- the bin edges increase, start and end at the mapping's ends, and hold the exact bounds of the difficulty tiers;
- every bin of tiers B and C spans the same ratio of EDIs, and the bins of A and D change their width gradually;
- each EDI falls in the bin whose edges enclose it, and each candidate's bin lies in its difficulty tier;
- a mapping built from EDIs ends at their extremes, unless an extreme lies beyond the limit that keeps the mapping
  increasing;
- a suite size that does not split into equal numbers of bins per tier is refused;
- a mapping read back from its JSON values equals the original.
"""

import numpy as np
import pytest

from sunnbear._core.benchmark.suites.pipeline.selection import DifficultyTier, EdiBinMapping

_N_BISECTION_FEVALS = 40
# The mapping's ends, 4.3 and 83.0, lie beyond the EDIs of 5 and 80 that the line of tiers B and C reaches at x = 0
# and x = 1.
_MAPPING = EdiBinMapping(edi_lower_end=4.3, edi_upper_end=83.0, n_bisection_fevals=_N_BISECTION_FEVALS)


@pytest.mark.parametrize("suite_size", [64, 1024])
def test_the_bin_edges_increase_between_the_ends_and_hold_the_tier_bounds(suite_size: int):
    """A suite has 1 more edge than bins; the edges increase from the lower end to the upper end, and hold the bounds
    10, 20 and 40 between the tiers at the quarters of the bins."""
    # --- act --------------------------
    edges = _MAPPING.compute_bin_edges(suite_size)

    # --- assert -----------------------
    quarter = suite_size // 4
    assert len(edges) == suite_size + 1
    assert np.all(np.diff(edges) > 0)
    assert (edges[0], edges[-1]) == (4.3, 83.0)
    assert [edges[quarter], edges[2 * quarter], edges[3 * quarter]] == [10.0, 20.0, 40.0]


def test_the_bins_of_b_and_c_span_equal_ratios_and_those_of_a_and_d_change_gradually():
    """In a suite of 64, the 32 bins of B and C each span a ratio of 2^(1/16). The bins of A widen toward the lower
    end, which lies below the line of B and C, and the bins of D widen toward the upper end, which lies above that
    line; the bins next to B and C span nearly the ratio of those tiers."""
    # --- act --------------------------
    ratios = np.diff(np.log(_MAPPING.compute_bin_edges(64)))

    # --- assert -----------------------
    ratio_b_c = np.log(2) / 16
    np.testing.assert_allclose(ratios[16:48], ratio_b_c, rtol=1e-12)
    assert np.all(np.diff(ratios[:16]) < 0)
    assert np.all(np.diff(ratios[48:]) > 0)
    assert ratios[15] == pytest.approx(ratio_b_c, rel=0.02)
    assert ratios[48] == pytest.approx(ratio_b_c, rel=0.02)


def test_each_edi_falls_in_the_bin_whose_edges_enclose_it_and_in_the_bin_of_its_tier():
    """An EDI at an edge falls in the bin that starts there, EDIs beyond the ends fall in the first and the last bin,
    and the bin of each of 1000 random EDIs lies in the quarter of the bins that belongs to
    the EDI's difficulty tier."""
    # --- arrange ----------------------
    edges = _MAPPING.compute_bin_edges(64)
    rng = np.random.default_rng(seed=1)
    edis = np.exp(rng.uniform(np.log(4.3), np.log(83.0), size=1000))

    # --- act --------------------------
    edge_bin_indices = _MAPPING.compute_bin_indices(
        np.array([1.0, edges[3], 10.0, 20.0, 40.0, 83.0, 200.0]), suite_size=64
    )
    bin_indices = _MAPPING.compute_bin_indices(edis, suite_size=64)

    # --- assert -----------------------
    assert edge_bin_indices.tolist() == [0, 3, 16, 32, 48, 63, 63]
    assert np.all((edges[bin_indices] <= edis) & (edis < edges[bin_indices + 1]))
    tiers = list(DifficultyTier)
    assert [tiers[bin_index // 16] for bin_index in bin_indices] == [
        DifficultyTier.from_edi(edi, n_bisection_fevals=_N_BISECTION_FEVALS) for edi in edis
    ]


@pytest.mark.parametrize(
    "edis, ends_expected",
    [
        pytest.param([4.3, 30.0, 83.0], (4.3, 83.0), id="extremes_beyond_the_line"),
        pytest.param([6.0, 30.0, 70.0], (6.0, 70.0), id="extremes_within_the_limits"),
        pytest.param([20.0, 30.0], (5 * np.sqrt(2), 80 / np.sqrt(2)), id="extremes_set_to_the_limits"),
    ],
)
def test_a_mapping_from_edis_ends_at_their_extremes_within_the_limits(edis, ends_expected):
    """The mapping's ends are the smallest and the largest EDI. A smallest EDI above 5*sqrt(2), or a largest one below
    80/sqrt(2), is replaced by that limit, and the edges of the mapping then still increase."""
    # --- act --------------------------
    mapping = EdiBinMapping.from_edis(np.array(edis), n_bisection_fevals=_N_BISECTION_FEVALS)

    # --- assert -----------------------
    assert (mapping.edi_lower_end, mapping.edi_upper_end) == pytest.approx(ends_expected, rel=1e-12)
    assert np.all(np.diff(mapping.compute_bin_edges(1024)) > 0)


def test_a_suite_size_that_splits_unevenly_over_the_tiers_is_refused():
    """A suite of 30 test problems, which does not split into equal numbers of bins over the 4 tiers, is refused."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"^A suite of 30 test problems cannot give each of the 4 difficulty tiers"):
        _MAPPING.compute_bin_edges(30)


def test_a_mapping_read_back_from_its_json_values_equals_the_original():
    """`from_json_values` rebuilds the mapping from the output of `to_json_values`."""
    # --- act / assert -----------------
    assert EdiBinMapping.from_json_values(_MAPPING.to_json_values()) == _MAPPING
