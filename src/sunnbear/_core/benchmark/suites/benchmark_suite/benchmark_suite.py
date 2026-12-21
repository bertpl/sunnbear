"""`BenchmarkSuite` is a named selection of test problems to benchmark solvers on."""

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Self

from sunnbear._core.problems.core import ProblemId, TestProblem

# `BenchmarkSuiteDetailedResults` is imported for type checking only: its module imports this one.
if TYPE_CHECKING:
    from .benchmark_suite_detailed_results import BenchmarkSuiteDetailedResults


# ==================================================================================================
#  BenchmarkSuite
# ==================================================================================================
@dataclass(frozen=True)
class BenchmarkSuite:
    """A `BenchmarkSuite` is a named selection of test problems to benchmark solvers on.

    A suite belongs to 1 `BenchmarkSuiteSeries`, which creates it and gives it its name and aliases. A suite is known by
    its name and by each of its aliases. The suite stores its name and aliases, so that a suite read back from a file
    needs no lookup of its series.

    Attributes:
        series_id: The `series_id` of the suite's series, such as ``sb-a``.
        name: The suite's name, such as ``sb-256a``.
        aliases: The suite's other names, such as ``sb-small``; most suites have none.
        problem_ids: The ids of the suite's test problems.
    """

    series_id: str
    name: str
    aliases: tuple[str, ...]
    problem_ids: tuple[ProblemId, ...]

    # --------------------------------------------------------------------------
    #  Test problems
    # --------------------------------------------------------------------------
    def load_test_problems(self) -> list[TestProblem]:
        """Return the suite's test problems, calibrated with the c-ranges of the shipped build details.

        The c-ranges always come from the shipped build details, even for a suite that a different pipeline run built,
        so such a suite raises `ValueError` when 1 of its test problems has no c-range there. The first call in a
        process may download the build details, which takes seconds.

        Raises:
            ValueError: If a test problem of the suite has no c-range in the shipped build details.
            ArtifactError: If the shipped build details cannot be loaded, or hold no c-ranges.
        """
        # The loader is imported here, because a module-level import would be circular: `built_in_loaders` imports the
        # pipeline, and the pipeline imports this module to create `BenchmarkSuite` objects.
        from sunnbear._core.benchmark.suites.built_in_loaders import load_test_problems

        return load_test_problems(self.problem_ids)

    def load_detailed_results(self) -> "BenchmarkSuiteDetailedResults":
        """Return every solve of the core solver configs on the suite's test problems, from the shipped artifacts.

        The suite must be a built-in suite, because the shipped artifacts hold only the solves that the run of the
        shipped build details made on the largest suite of each series; this method returns those of the solves that
        are on the suite's test problems. The first call per series in a process may download its artifact, which takes
        seconds.

        Raises:
            ValueError: If a test problem of the suite has no solves in its series' detailed results.
            ArtifactError: If the series has no detailed results, they do not come from the run of the shipped build
                details, or they cannot be loaded.
        """
        # The import sits here for the same reason as in `load_test_problems`.
        from sunnbear._core.benchmark.suites.built_in_loaders import load_shipped_detailed_results

        return load_shipped_detailed_results(self.series_id).filtered_to(self)

    # --------------------------------------------------------------------------
    #  Files
    # --------------------------------------------------------------------------
    def to_json_values(self) -> dict[str, Any]:
        """Return the suite as JSON values, with its problem ids as strings."""
        return {
            "series_id": self.series_id,
            "name": self.name,
            "aliases": list(self.aliases),
            "problem_ids": list(map(str, self.problem_ids)),
        }

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the suite that the output of `to_json_values` holds."""
        return cls(
            series_id=json_values["series_id"],
            name=json_values["name"],
            aliases=tuple(json_values["aliases"]),
            problem_ids=tuple(map(ProblemId.from_string, json_values["problem_ids"])),
        )
