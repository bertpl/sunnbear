"""This module declares the data artifacts of a benchmark suite pipeline run over the shipped test problems.

- `BenchmarkSuitesBuildDetailsDeclaration` declares `benchmark_suites_build_details`: the run's build details, as the
  files of `BenchmarkSuitesBuildDetails.to_files`;
- `DETAILED_RESULTS_DECLARATION_PER_SERIES` holds, per built-in series of benchmark suites, the declaration of the
  artifact `benchmark_suites_detailed_results_<series id>`: the `BenchmarkSuiteDetailedResults` of the series' largest
  suite, with the series id's hyphens written as underscores, because an artifact's name holds none.

The files of each artifact are downloaded from a data release, and the artifact's manifest ships in the package. The
manifest of a detailed results artifact records the content hash of the build details artifact of the same run under
its input artifact hashes, so that a reader can check that both artifacts come from 1 run.

A consumer reads the artifacts through their loaders and the read methods of the values that those return, not by
parsing the files: the layout of the files may change between sunnbear versions.
"""

from collections.abc import Mapping

from sunnbear._core.artifacts import ArtifactDeclaration, ArtifactError, ArtifactSource, ArtifactStore
from sunnbear._core.benchmark.suites.benchmark_suite import BUILT_IN_SERIES, BenchmarkSuiteDetailedResults

from .state import BenchmarkSuitesBuildDetails


# ==================================================================================================
#  BenchmarkSuitesBuildDetailsDeclaration
# ==================================================================================================
class BenchmarkSuitesBuildDetailsDeclaration(ArtifactDeclaration[BenchmarkSuitesBuildDetails]):
    """`BenchmarkSuitesBuildDetailsDeclaration` declares the `benchmark_suites_build_details` artifact."""

    name = "benchmark_suites_build_details"
    source = ArtifactSource.DOWNLOAD

    @classmethod
    def to_files(cls, value: BenchmarkSuitesBuildDetails) -> dict[str, bytes]:
        """Return the files of `BenchmarkSuitesBuildDetails.to_files`."""
        return value.to_files()

    @classmethod
    def from_files(cls, files: Mapping[str, bytes]) -> BenchmarkSuitesBuildDetails:
        """Rebuild the build details from their files.

        Raises:
            ArtifactError: If this sunnbear cannot read the files: `BenchmarkSuitesBuildDetails.from_files` refuses
                them with a `KeyError` or a `ValueError`, whose cases it lists.
        """
        try:
            return BenchmarkSuitesBuildDetails.from_files(files)
        except (KeyError, ValueError) as error:
            raise ArtifactError(f"This sunnbear cannot read the benchmark suites build details: {error}") from error


# ==================================================================================================
#  load_benchmark_suites_build_details
# ==================================================================================================
def load_benchmark_suites_build_details() -> BenchmarkSuitesBuildDetails:
    """Return the build details of the shipped benchmark suites, downloading the artifact unless the cache holds it.

    Raises:
        ArtifactError: If the artifact cannot be downloaded, or this sunnbear cannot read its files.
    """
    return ArtifactStore.load(BenchmarkSuitesBuildDetailsDeclaration)


# ==================================================================================================
#  Detailed results declarations
# ==================================================================================================
def _declare_detailed_results_artifact(series_id: str) -> type[ArtifactDeclaration[BenchmarkSuiteDetailedResults]]:
    """Return the declaration of the detailed results artifact of the series with `series_id`."""

    class DetailedResultsDeclaration(ArtifactDeclaration[BenchmarkSuiteDetailedResults]):
        """The declaration of 1 series' `benchmark_suites_detailed_results_<series id>` artifact."""

        name = f"benchmark_suites_detailed_results_{series_id.replace('-', '_')}"
        source = ArtifactSource.DOWNLOAD

        @classmethod
        def to_files(cls, value: BenchmarkSuiteDetailedResults) -> dict[str, bytes]:
            """Return the files of `BenchmarkSuiteDetailedResults.to_files`."""
            return value.to_files()

        @classmethod
        def from_files(cls, files: Mapping[str, bytes]) -> BenchmarkSuiteDetailedResults:
            """Rebuild the detailed results from their files.

            Raises:
                ArtifactError: If this sunnbear cannot read the files: `BenchmarkSuiteDetailedResults.from_files`
                    refuses them with a `KeyError` or a `ValueError`.
            """
            try:
                return BenchmarkSuiteDetailedResults.from_files(files)
            except (KeyError, ValueError) as error:
                raise ArtifactError(
                    f"This sunnbear cannot read the detailed results of {series_id}: {error}"
                ) from error

    return DetailedResultsDeclaration


DETAILED_RESULTS_DECLARATION_PER_SERIES: dict[str, type[ArtifactDeclaration[BenchmarkSuiteDetailedResults]]] = {
    series.series_id: _declare_detailed_results_artifact(series.series_id) for series in BUILT_IN_SERIES
}
