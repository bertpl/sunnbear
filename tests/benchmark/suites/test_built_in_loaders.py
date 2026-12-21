"""The loaders of `built_in_loaders` find a built-in benchmark suite by its name or alias, and calibrate built-in test
problems with the c-ranges of the shipped build details. The tests replace the shipped build details with example build
details."""

import pytest

from sunnbear._core.artifacts import ArtifactError, ArtifactStore
from sunnbear._core.benchmark.suites import built_in_loaders
from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuite
from sunnbear._core.benchmark.suites.built_in_loaders import (
    load_benchmark_suite,
    load_detailed_results,
    load_test_problems,
)
from sunnbear._core.benchmark.suites.pipeline.selection import SuiteSelectionDetails
from sunnbear._core.problems.core import CRange, ProblemId
from tests.benchmark.suites.pipeline.example_states import example_suite_detailed_results

_PROBLEM_IDS = (ProblemId.from_string("f99.801[p1=0.2]"), ProblemId.from_string("f99.802[p1=3]"))
_C_RANGES = {_PROBLEM_IDS[0]: CRange(c_min=-0.5, c_max=0.5), _PROBLEM_IDS[1]: CRange(c_min=0.0, c_max=1.0)}
_SUITE = BenchmarkSuite(series_id="sb-a", name="sb-2a", aliases=("sb-small",), problem_ids=_PROBLEM_IDS)


# ==================================================================================================
#  Example build details
# ==================================================================================================
class _ExampleBuildDetails:
    """`_ExampleBuildDetails` implements `suite_selection_details` and `c_ranges`, with `_SUITE` as its only suite."""

    def __init__(self, *, is_finished: bool = True) -> None:
        """Store whether the stages are finished; for an unfinished stage, the accessors return ``None``, as real build
        details do."""
        self.is_finished = is_finished

    def suite_selection_details(self) -> dict[str, SuiteSelectionDetails] | None:
        """Return the selection details of `_SUITE`, keyed by its name."""
        if self.is_finished:
            return {_SUITE.name: SuiteSelectionDetails(benchmark_suite=_SUITE, diversity=1.0)}
        else:
            return None

    def c_ranges(self) -> dict[ProblemId, CRange] | None:
        """Return the c-range of each test problem of `_SUITE`."""
        if self.is_finished:
            return dict(_C_RANGES)
        else:
            return None


@pytest.fixture(autouse=True)
def _example_build_details(monkeypatch):
    """Make the loaders read `_ExampleBuildDetails` in place of the shipped build details."""
    monkeypatch.setattr(built_in_loaders, "_load_shipped_build_details", _ExampleBuildDetails)


# ==================================================================================================
#  load_benchmark_suite
# ==================================================================================================
@pytest.mark.parametrize("name_or_alias", ["sb-2a", "sb-small"])
def test_a_suite_loads_by_its_name_or_its_alias(name_or_alias):
    """`load_benchmark_suite` finds the suite by its name and by each of its aliases."""
    # --- arrange / act ----------------
    suite = load_benchmark_suite(name_or_alias)

    # --- assert -----------------------
    assert suite == _SUITE


def test_an_unknown_suite_name_raises_with_the_known_names():
    """`load_benchmark_suite` refuses a text that names no suite, and lists the known names and aliases."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"'sb-huge'.*sb-2a, sb-small"):
        load_benchmark_suite("sb-huge")


# ==================================================================================================
#  load_test_problems
# ==================================================================================================
def test_test_problems_load_calibrated_in_the_order_of_their_ids():
    """`load_test_problems` takes ids as `ProblemId` or as strings, and returns each calibrated with its c-range, in the
    order of the ids."""
    # --- arrange ----------------------
    problem_ids = [str(_PROBLEM_IDS[1]), _PROBLEM_IDS[0]]

    # --- act --------------------------
    test_problems = load_test_problems(problem_ids)

    # --- assert -----------------------
    assert [(test_problem.id, test_problem.c_range) for test_problem in test_problems] == [
        (_PROBLEM_IDS[1], _C_RANGES[_PROBLEM_IDS[1]]),
        (_PROBLEM_IDS[0], _C_RANGES[_PROBLEM_IDS[0]]),
    ]


def test_a_test_problem_without_a_c_range_raises():
    """`load_test_problems` refuses an id that has no c-range in the build details."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"1 test problem\(s\) have no c-range.*f99\.801\[p1=0\.4\]"):
        load_test_problems([_PROBLEM_IDS[0], "f99.801[p1=0.4]"])


def test_a_suite_loads_its_test_problems_through_load_test_problems():
    """`BenchmarkSuite.load_test_problems` returns what `load_test_problems` returns for the suite's ids."""
    # --- arrange / act ----------------
    test_problems = _SUITE.load_test_problems()

    # --- assert -----------------------
    assert test_problems == load_test_problems(_SUITE.problem_ids)


# ==================================================================================================
#  Build details
# ==================================================================================================
def test_build_details_without_suite_selection_or_c_ranges_raise(monkeypatch):
    """Both loaders raise `ArtifactError` when the build details hold no suite selection or no c-ranges."""
    # --- arrange ----------------------
    monkeypatch.setattr(
        built_in_loaders, "_load_shipped_build_details", lambda: _ExampleBuildDetails(is_finished=False)
    )

    # --- act / assert -----------------
    with pytest.raises(ArtifactError, match="no suite selection"):
        load_benchmark_suite("sb-2a")
    with pytest.raises(ArtifactError, match="no c-ranges"):
        load_test_problems(_PROBLEM_IDS)


def test_the_shipped_build_details_load_once_per_process(monkeypatch):
    """`_load_shipped_build_details` loads the build details on its first call and returns the same object after."""
    # --- arrange ----------------------
    monkeypatch.undo()
    loaded_build_details = []

    def load_example_build_details() -> _ExampleBuildDetails:
        """Record and return a new `_ExampleBuildDetails`."""
        loaded_build_details.append(_ExampleBuildDetails())
        return loaded_build_details[-1]

    monkeypatch.setattr(built_in_loaders, "load_benchmark_suites_build_details", load_example_build_details)
    built_in_loaders._load_shipped_build_details.cache_clear()

    # --- act --------------------------
    first = built_in_loaders._load_shipped_build_details()
    second = built_in_loaders._load_shipped_build_details()
    built_in_loaders._load_shipped_build_details.cache_clear()

    # --- assert -----------------------
    assert first is second
    assert loaded_build_details == [first]


# ==================================================================================================
#  load_detailed_results
# ==================================================================================================
def test_a_suites_detailed_results_are_its_series_detailed_results_filtered_to_the_suite(monkeypatch):
    """`BenchmarkSuite.load_detailed_results` loads the detailed results of the suite's series once per process,
    after checking that they come from the run of the shipped build details, and keeps the solves of the suite's test
    problems."""
    # --- arrange ----------------------
    checked_series_ids = []
    series_detailed_results = example_suite_detailed_results([*_PROBLEM_IDS, ProblemId.from_string("f99.801[p1=9]")])
    monkeypatch.setattr(built_in_loaders, "check_detailed_results_match_build_details", checked_series_ids.append)
    monkeypatch.setattr(ArtifactStore, "load", classmethod(lambda cls, declaration_cls: series_detailed_results))
    built_in_loaders._load_shipped_detailed_results.cache_clear()

    # --- act --------------------------
    detailed_results = _SUITE.load_detailed_results()
    load_detailed_results(_SUITE)
    built_in_loaders._load_shipped_detailed_results.cache_clear()

    # --- assert -----------------------
    assert detailed_results.problem_ids == frozenset(_PROBLEM_IDS)
    assert checked_series_ids == ["sb-a"]


def test_a_suite_of_a_series_without_detailed_results_is_refused():
    """A suite whose series is not built in has no detailed results."""
    # --- arrange ----------------------
    suite = BenchmarkSuite(series_id="other", name="other-2", aliases=(), problem_ids=_PROBLEM_IDS)

    # --- act / assert -----------------
    with pytest.raises(ArtifactError, match="'other' has no shipped detailed results"):
        load_detailed_results(suite)
