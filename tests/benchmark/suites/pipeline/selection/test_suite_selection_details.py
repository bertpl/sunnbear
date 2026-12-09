"""These tests check `SuiteSelectionDetails`, which records how 1 suite was selected:

- details read back from their JSON values equal the original, with and without EDI bins;
- JSON values without a key for the bins give details without bins.
"""

import pytest

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuite
from sunnbear._core.benchmark.suites.pipeline.selection import SuiteEdiBinInfo, SuiteSelectionDetails
from tests.benchmark.suites.pipeline.example_states import example_problem_ids

_SUITE = BenchmarkSuite(
    series_id="sb-a", name="sb-4a", aliases=("sb-example",), problem_ids=tuple(example_problem_ids(4))
)
_EDI_BIN_INFO = SuiteEdiBinInfo(
    suite_size=4, merged_bin_ranges=(), n_candidates_per_bin=(2, 1, 1, 3), n_test_problems_per_bin=(1, 1, 1, 1)
)


@pytest.mark.parametrize("edi_bin_info", [None, _EDI_BIN_INFO])
def test_details_read_back_from_their_json_values_equal_the_original(edi_bin_info):
    """`from_json_values` rebuilds the details from the output of `to_json_values`."""
    # --- arrange ----------------------
    selection_details = SuiteSelectionDetails(benchmark_suite=_SUITE, diversity=0.25, edi_bin_info=edi_bin_info)

    # --- act / assert -----------------
    assert SuiteSelectionDetails.from_json_values(selection_details.to_json_values()) == selection_details


def test_json_values_without_a_key_for_the_bins_give_details_without_bins():
    """Build details that were written without EDI bins hold no key ``edi_bin_info`` per suite, and still read back."""
    # --- arrange ----------------------
    json_values = {"benchmark_suite": _SUITE.to_json_values(), "diversity": 0.25}

    # --- act / assert -----------------
    assert SuiteSelectionDetails.from_json_values(json_values) == SuiteSelectionDetails(
        benchmark_suite=_SUITE, diversity=0.25
    )
