"""`PipelineWorkspace` is the only code that writes the files of the benchmark suite pipeline's workspace.

The workspace directory holds:

- under ``manifests``, the `PipelineStageManifest` of each stage that ran, as a JSON file named after the stage's
  `PipelineStageId`;
- under ``benchmark_suites_build_details``, the files of the run's build details;
- under ``benchmark_suites_detailed_results``, 1 directory per series, named after its `series_id`, with the files of
  the series' `BenchmarkSuiteDetailedResults`;
- ``progress.json``, the run's latest `PipelineProgress`, rewritten while the run goes on.

Every file is written under a temporary name and then renamed, so a file under its final name is always complete.
"""

import json
import shutil
from collections.abc import Mapping
from pathlib import Path

from .progress import PipelineProgress
from .stage_manifest import PipelineStageManifest

_MANIFESTS_DIR_NAME = "manifests"
_BUILD_DETAILS_DIR_NAME = "benchmark_suites_build_details"
_DETAILED_RESULTS_DIR_NAME = "benchmark_suites_detailed_results"
_PROGRESS_FILE_NAME = "progress.json"
_MANIFEST_FILE_SUFFIX = ".json"
_TEMPORARY_FILE_SUFFIX = ".tmp"


# ==================================================================================================
#  PipelineWorkspace
# ==================================================================================================
class PipelineWorkspace:
    """`PipelineWorkspace` writes the workspace's manifests, progress file, build details and suite detailed results.

    `PipelineWorkspace` also reads back the progress file, the build details and the suite detailed results.
    """

    def __init__(self, path: Path) -> None:
        """Create a workspace for the directory at `path`, which need not exist yet."""
        self.path = path

    def write_manifest(self, manifest: PipelineStageManifest) -> None:
        """Write `manifest` to the manifest file of its stage, replacing an earlier one.

        The JSON has sorted keys, so the same manifest is always written as the same bytes.
        """
        manifest_file = self.path / _MANIFESTS_DIR_NAME / f"{manifest.stage_id}{_MANIFEST_FILE_SUFFIX}"
        manifest_json = json.dumps(manifest.model_dump(mode="json"), sort_keys=True, indent=2) + "\n"
        self._write_atomically(manifest_file, manifest_json.encode())

    def write_progress(self, progress: PipelineProgress) -> None:
        """Write `progress` to the progress file, replacing the progress written before."""
        progress_json = json.dumps(progress.model_dump(mode="json"), sort_keys=True, indent=2) + "\n"
        self._write_atomically(self.path / _PROGRESS_FILE_NAME, progress_json.encode())

    def read_progress(self) -> PipelineProgress:
        """Return the `PipelineProgress` in the progress file."""
        return PipelineProgress.model_validate_json((self.path / _PROGRESS_FILE_NAME).read_text())

    def write_build_details_files(self, files: Mapping[str, bytes]) -> None:
        """Write the files of a run's build details, given as file names mapped to their contents.

        The files replace those of an earlier run: the directory of the build details is emptied first, so the files of
        an earlier run that wrote more files do not remain. Each file is complete, but an interrupted call leaves only
        some of the files.
        """
        build_details_dir = self.path / _BUILD_DETAILS_DIR_NAME
        shutil.rmtree(build_details_dir, ignore_errors=True)
        for name, content in files.items():
            self._write_atomically(build_details_dir / name, content)

    def read_build_details_files(self) -> dict[str, bytes]:
        """Return the workspace's build details files, each file name mapped to its content."""
        build_details_dir = self.path / _BUILD_DETAILS_DIR_NAME
        return {file.name: file.read_bytes() for file in sorted(build_details_dir.iterdir())}

    def write_suite_detailed_results_files(self, files_per_series_id: Mapping[str, Mapping[str, bytes]]) -> None:
        """Write the files of a run's suite detailed results, given per `series_id` as file names mapped to contents.

        The files replace those of an earlier run, as in `write_build_details_files`: a run whose suite detailed results
        stage did not finish passes no series, and leaves no files of an earlier run.
        """
        detailed_results_dir = self.path / _DETAILED_RESULTS_DIR_NAME
        shutil.rmtree(detailed_results_dir, ignore_errors=True)
        for series_id, files in files_per_series_id.items():
            for name, content in files.items():
                self._write_atomically(detailed_results_dir / series_id / name, content)

    def read_suite_detailed_results_files(self) -> dict[str, dict[str, bytes]]:
        """Return the workspace's suite detailed results files per `series_id`, each file name mapped to its content.

        Return an empty mapping when the workspace holds no suite detailed results.
        """
        detailed_results_dir = self.path / _DETAILED_RESULTS_DIR_NAME
        if detailed_results_dir.is_dir():
            return {
                series_dir.name: {file.name: file.read_bytes() for file in sorted(series_dir.iterdir())}
                for series_dir in sorted(detailed_results_dir.iterdir())
            }
        else:
            return {}

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _write_atomically(file: Path, content: bytes) -> None:
        """Write `content` to `file` under a temporary name, then rename it; create the parent directories first."""
        file.parent.mkdir(parents=True, exist_ok=True)
        temporary_file = file.with_name(file.name + _TEMPORARY_FILE_SUFFIX)
        temporary_file.write_bytes(content)
        temporary_file.replace(file)
