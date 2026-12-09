"""These tests check `SuiteSelectionDetails`, which records how 1 suite was selected:

- details read back from their JSON values equal the original, with and without EDI bins, separations and a distance
  to the a-series suite;
- JSON values without the keys for the bins and the separations give details without them.
"""

import pytest

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuite
from sunnbear._core.benchmark.suites.pipeline.selection import (
    SuiteEdiBinInfo,
    SuiteSelectionDetails,
    SuiteSeparationInfo,
)
from tests.benchmark.suites.pipeline.example_states import example_problem_ids

_SUITE = BenchmarkSuite(
    series_id="sb-a", name="sb-4a", aliases=("sb-example",), problem_ids=tuple(example_problem_ids(4))
)
_EDI_BIN_INFO = SuiteEdiBinInfo(
    suite_size=4, merged_bin_ranges=(), n_candidates_per_bin=(2, 1, 1, 3), n_test_problems_per_bin=(1, 1, 1, 1)
)


_SEPARATION_INFO = SuiteSeparationInfo(
    l1_separations=(1.0, 1.0, 2.0, 4.0), formula_scaled_l1_separations=(0.5, 0.5, 1.0, 2.0)
)


@pytest.mark.parametrize(
    "edi_bin_info, separation_info, distance_to_a_series_suite",
    [(None, None, None), (_EDI_BIN_INFO, _SEPARATION_INFO, None), (_EDI_BIN_INFO, _SEPARATION_INFO, 0.125)],
)
def test_details_read_back_from_their_json_values_equal_the_original(
    edi_bin_info, separation_info, distance_to_a_series_suite
):
    """`from_json_values` rebuilds the details from the output of `to_json_values`."""
    # --- arrange ----------------------
    selection_details = SuiteSelectionDetails(
        benchmark_suite=_SUITE,
        diversity=0.25,
        edi_bin_info=edi_bin_info,
        separation_info=separation_info,
        distance_to_a_series_suite=distance_to_a_series_suite,
    )

    # --- act / assert -----------------
    assert SuiteSelectionDetails.from_json_values(selection_details.to_json_values()) == selection_details


def test_json_values_without_the_keys_for_the_bins_and_the_separations_give_details_without_them():
    """Build details that were written without EDI bins and separations hold neither key per suite, and still read
    back."""
    # --- arrange ----------------------
    json_values = {"benchmark_suite": _SUITE.to_json_values(), "diversity": 0.25}

    # --- act / assert -----------------
    assert SuiteSelectionDetails.from_json_values(json_values) == SuiteSelectionDetails(
        benchmark_suite=_SUITE, diversity=0.25
    )
