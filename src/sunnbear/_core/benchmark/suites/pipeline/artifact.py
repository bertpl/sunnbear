"""This module declares the data artifacts of a benchmark suite pipeline run over the shipped test problems.

- `BenchmarkSuitesBuildDetailsDeclaration` declares `benchmark_suites_build_details`: the run's build details, as the
  files of `BenchmarkSuitesBuildDetails.to_files`;
- `DETAILED_RESULTS_DECLARATION_PER_SERIES` holds, per built-in series of benchmark suites, the declaration of the
  artifact `benchmark_suites_detailed_results_<series id>`, which holds the `BenchmarkSuiteDetailedResults` of the
  series' largest suite. The artifact's name writes the series id's hyphens as underscores, because an artifact's name
  holds no hyphens.

The files of each artifact are downloaded from a data release, and the artifact's manifest ships in the package.

The manifest of a detailed results artifact records the content hash of the build details artifact of the same run
under its input artifact hashes, so that `load_benchmark_suites_detailed_results` can check that both artifacts come
from 1 run.

A consumer reads the artifacts through their loaders and the read methods of the values that the loaders return, not by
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

    class BenchmarkSuitesDetailedResultsDeclaration(ArtifactDeclaration[BenchmarkSuiteDetailedResults]):
        """`BenchmarkSuitesDetailedResultsDeclaration` declares 1 series' detailed results artifact."""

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

    return BenchmarkSuitesDetailedResultsDeclaration


DETAILED_RESULTS_DECLARATION_PER_SERIES: dict[str, type[ArtifactDeclaration[BenchmarkSuiteDetailedResults]]] = {
    series.series_id: _declare_detailed_results_artifact(series.series_id) for series in BUILT_IN_SERIES
}


# ==================================================================================================
#  load_benchmark_suites_detailed_results
# ==================================================================================================
def load_benchmark_suites_detailed_results(series_id: str) -> BenchmarkSuiteDetailedResults:
    """Return the shipped detailed results of the series with `series_id`, checked against the build details.

    The detailed results artifact records the content hash of the build details artifact of its run; when a cache or a
    checkout mixes the artifacts of 2 runs, this function raises before a reader combines their values. Loading the
    artifact downloads its data files, unless the cache holds them.

    Raises:
        ArtifactError: If the series has no detailed results artifact, its recorded content hash differs from that of
            the shipped build details, a manifest cannot be read, or the artifact cannot be loaded.
    """
    if series_id not in DETAILED_RESULTS_DECLARATION_PER_SERIES:
        raise ArtifactError(f"The series {series_id!r} has no shipped detailed results.")
    else:
        declaration_cls = DETAILED_RESULTS_DECLARATION_PER_SERIES[series_id]
        detailed_results_manifest = ArtifactStore.load_manifest(declaration_cls)
        recorded_hash = detailed_results_manifest.input_artifact_hashes.get(BenchmarkSuitesBuildDetailsDeclaration.name)
        shipped_hash = ArtifactStore.load_manifest(BenchmarkSuitesBuildDetailsDeclaration).content_hash
        if recorded_hash != shipped_hash:
            raise ArtifactError(
                f"The detailed results {detailed_results_manifest.short_identity} come from the pipeline run that "
                f"built the build details with content hash {recorded_hash}, but the shipped build details have "
                f"content hash {shipped_hash}."
            )
        else:
            return ArtifactStore.load(declaration_cls)
