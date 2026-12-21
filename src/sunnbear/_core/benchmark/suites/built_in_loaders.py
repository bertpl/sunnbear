"""This module loads the built-in benchmark suites and test problems from the shipped build details.

- `load_benchmark_suite` returns a built-in benchmark suite by its name or 1 of its aliases;
- `load_test_problems` returns built-in test problems by their ids, each calibrated with its c-range;
- `load_detailed_results` returns the detailed results of a built-in benchmark suite.

`load_test_problems` reads the c-ranges from the shipped build details, even for ids that another build of the
benchmark suites selected, so such an id raises `ValueError` when the shipped build details hold no c-range for it. The
first call in a process downloads the build details unless the local artifact cache holds them, and later calls in the
same process reuse the loaded build details.
"""

from collections.abc import Iterable
from functools import cache

from sunnbear._core.artifacts import ArtifactError, ArtifactStore
from sunnbear._core.problems.core import FormulaRegistry, ProblemId, TestProblem

from .benchmark_suite import BenchmarkSuite, BenchmarkSuiteDetailedResults
from .pipeline import (
    DETAILED_RESULTS_DECLARATION_PER_SERIES,
    BenchmarkSuitesBuildDetails,
    check_detailed_results_match_build_details,
    load_benchmark_suites_build_details,
)


# ==================================================================================================
#  load_benchmark_suite
# ==================================================================================================
def load_benchmark_suite(name_or_alias: str) -> BenchmarkSuite:
    """Return the built-in benchmark suite with `name_or_alias` as name or alias, from the shipped build details.

    The first call in a process may download the build details, which takes seconds.

    Raises:
        ValueError: If no built-in benchmark suite has `name_or_alias` as its name or 1 of its aliases.
        ArtifactError: If the shipped build details cannot be loaded, or hold no suite selection.
    """
    all_selection_details = _load_shipped_build_details().suite_selection_details()
    if all_selection_details is None:
        raise ArtifactError("The shipped benchmark suites build details hold no suite selection.")
    suites = [selection_details.benchmark_suite for selection_details in all_selection_details.values()]
    matching_suites = [suite for suite in suites if name_or_alias in (suite.name, *suite.aliases)]
    if matching_suites:
        return matching_suites[0]
    else:
        known_names_and_aliases = ", ".join(name for suite in suites for name in (suite.name, *suite.aliases))
        raise ValueError(
            f"No built-in benchmark suite is called {name_or_alias!r}; the known names and aliases are: "
            f"{known_names_and_aliases}."
        )


# ==================================================================================================
#  load_test_problems
# ==================================================================================================
def load_test_problems(problem_ids: Iterable[ProblemId | str]) -> list[TestProblem]:
    """Return the built-in test problems of `problem_ids`, calibrated with the c-ranges of the shipped build details.

    The first call in a process may download the build details, which takes seconds.

    Args:
        problem_ids: The ids of the test problems, as `ProblemId` or as canonical strings, such as
            ``"f2.1.5[p1=2^1.2,p2=0.4]"``; the returned test problems follow their order.

    Raises:
        ValueError: If an id has no c-range in the shipped build details, as for a test problem that the pipeline
            dropped before calibrating its c-range.
        ArtifactError: If the shipped build details cannot be loaded, or hold no c-ranges.
    """
    c_ranges = _load_shipped_build_details().c_ranges()
    if c_ranges is None:
        raise ArtifactError("The shipped benchmark suites build details hold no c-ranges.")
    parsed_problem_ids = [
        ProblemId.from_string(problem_id) if isinstance(problem_id, str) else problem_id for problem_id in problem_ids
    ]
    uncalibrated_problem_ids = [problem_id for problem_id in parsed_problem_ids if problem_id not in c_ranges]
    if uncalibrated_problem_ids:
        raise ValueError(
            f"{len(uncalibrated_problem_ids)} test problem(s) have no c-range in the shipped build details, such as "
            f"{uncalibrated_problem_ids[0]}."
        )
    else:
        return [
            FormulaRegistry.candidate_from_id(problem_id).calibrated(c_ranges[problem_id])
            for problem_id in parsed_problem_ids
        ]


# ==================================================================================================
#  load_detailed_results
# ==================================================================================================
def load_detailed_results(suite: BenchmarkSuite) -> BenchmarkSuiteDetailedResults:
    """Return the detailed results of the built-in suite `suite`: every solve of the core solver configs on it.

    The detailed results are those of the largest suite of `suite`'s series, filtered to `suite`'s test problems. The
    first call per series in a process may download the series' artifact, which takes seconds.

    Raises:
        ValueError: If a test problem of `suite` has no solves in its series' detailed results, as for a suite that
            another build of the benchmark suites selected.
        ArtifactError: If the series has no detailed results, they do not come from the run of the shipped build
            details, or they cannot be loaded.
    """
    return _load_shipped_detailed_results(suite.series_id).filtered_to(suite)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@cache
def _load_shipped_build_details() -> BenchmarkSuitesBuildDetails:
    """Return the shipped build details, loaded once per process.

    Loading them takes seconds, and loading a suite and then its test problems would load them twice. The build
    details' accessors return copies, so a caller cannot change the cached object.
    """
    return load_benchmark_suites_build_details()


@cache
def _load_shipped_detailed_results(series_id: str) -> BenchmarkSuiteDetailedResults:
    """Return the shipped detailed results of the series with `series_id`, loaded once per process.

    Raises:
        ArtifactError: If the series has no detailed results artifact, its artifact does not come from the run of the
            shipped build details, or it cannot be loaded.
    """
    if series_id not in DETAILED_RESULTS_DECLARATION_PER_SERIES:
        raise ArtifactError(f"The series {series_id!r} has no shipped detailed results.")
    else:
        check_detailed_results_match_build_details(series_id)
        return ArtifactStore.load(DETAILED_RESULTS_DECLARATION_PER_SERIES[series_id])
