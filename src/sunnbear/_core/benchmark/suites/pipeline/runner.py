"""`run_pipeline` runs the stages of the benchmark suite pipeline in order on a set of formulas.

`run_stages` runs a list of stages on 1 `PipelineState`, which `run_pipeline` builds from every stage of the package
`stages`.
"""

import datetime
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteDetailedResults
from sunnbear._core.problems.core import Formula
from sunnbear._core.utils.module_imports import worker_pool_for_modules
from sunnbear._core.utils.worker_pool import WorkerPool

from .core import (
    PipelineProgressTracker,
    PipelineStage,
    PipelineStageExecutionInfo,
    PipelineStageManifest,
    PipelineStop,
    PipelineStopError,
    PipelineWorkspace,
)
from .diversity_features import DiversityFeatureFactory
from .fidelity import PipelineFidelity
from .stages import (
    CandidateGenerationStage,
    CandidateValidationStage,
    CharacterizationStage,
    SuiteDetailedResultsStage,
    SuiteSelectionStage,
)
from .state import BenchmarkSuitesBuildDetails, PipelineState


# ==================================================================================================
#  run_pipeline
# ==================================================================================================
def run_pipeline(
    *,
    workspace_dir: Path,
    formulas: Sequence[Formula],
    n_workers: int | None = None,
    fidelity: PipelineFidelity,
    use_draft_selection: bool = False,
    on_stage_finished: Callable[[PipelineStageManifest], None] | None = None,
) -> "PipelineRunResult":
    """Run every stage of the benchmark suite pipeline on `formulas`, into the workspace directory `workspace_dir`.

    Every stage is recomputed, and its manifest replaces that of an earlier run. The stages share 1 `WorkerPool`, whose
    workers run only during the stages that need them, as `run_stages` describes.

    Args:
        workspace_dir: The directory for the manifests of the stages, and the build details and suite detailed results
            of the run.
        formulas: The formulas whose candidates the pipeline builds.
        n_workers: The number of worker processes; ``None`` for 1 per logical CPU. Each worker imports the modules that
            define `formulas` and `DiversityFeatureFactory.solver_configs`, so with more than 1 worker, no formula may
            be defined in an interactive session.
        fidelity: The `PipelineFidelity`, whose attributes set how much work the stages do.
        use_draft_selection: Whether suite selection gets a tenth of `fidelity`'s hours for each series, for a run
            whose benchmark suites are not used, such as a run that only checks the features and validation results of
            new formulas. `SearchTimeEstimator` still gives each of suite selection's max-div searches at least 1
            iteration per worker.
        on_stage_finished: Called with each stage's manifest as soon as the stage finishes, as `run_stages` describes.

    Returns:
        The run's result, as `run_stages` describes it.

    Raises:
        ValueError: If 1 of these holds:

            - a formula fails the checks of `Formula.build_all_candidates`;
            - `n_workers` is below 1, or above 1 while a formula is defined in an interactive session.
    """
    if use_draft_selection:
        selection_hours_per_series_id = fidelity.draft_selection_hours_per_series_id
    else:
        selection_hours_per_series_id = fidelity.selection_hours_per_series_id
    stages = [
        CandidateGenerationStage(formulas),
        CandidateValidationStage(),
        CharacterizationStage(fidelity.characterization_settings),
        SuiteSelectionStage(selection_hours_per_series_id=selection_hours_per_series_id),
        SuiteDetailedResultsStage(fidelity.suite_detailed_results_mc_size),
    ]
    module_names = {type(formula).__module__ for formula in formulas} | {
        config.declaring_module_name for config in DiversityFeatureFactory().solver_configs
    }
    with worker_pool_for_modules(n_workers=n_workers, module_names=module_names) as worker_pool:
        return run_stages(
            PipelineWorkspace(workspace_dir), stages, worker_pool=worker_pool, on_stage_finished=on_stage_finished
        )


# ==================================================================================================
#  run_stages
# ==================================================================================================
def run_stages(
    workspace: PipelineWorkspace,
    stages: Sequence[PipelineStage[Any]],
    *,
    worker_pool: WorkerPool,
    on_stage_finished: Callable[[PipelineStageManifest], None] | None = None,
) -> "PipelineRunResult":
    """Run `stages` in order on 1 new `PipelineState`; write each stage's manifest and the run's outcome to `workspace`.

    The run's outcome is its build details and, when the suite detailed results stage finishes, each series' suite
    detailed results.

    Each stage runs on the state accessor that the state creates for it, so `stages` must follow the run order of
    `PipelineStageId`, starting at its first member; the list may stop before its last member.

    Every stage receives `worker_pool`, and its manifest records the pool's number of workers. Before each stage,
    `run_stages` starts the pool's workers if the stage declares `needs_worker_pool`, and stops them if it does not:

    - consecutive stages that need the pool share its worker processes;
    - a stage that does not need the pool runs without the memory that idle workers hold.

    `run_stages` does not stop the workers after the last stage, or when a stage raises. The caller therefore passes a
    `worker_pool` with more than 1 worker inside its ``with`` block, whose end stops them.

    A stage that raises `PipelineStopError` stops the run: it writes no manifest, and the stages after it do not run.

    Whether a stage stops the run or not, the run then creates its build details and writes their files to `workspace`,
    and writes the files of the suite detailed results, if any; the files of both replace those of an earlier run.

    While the run goes on, a `PipelineProgressTracker` keeps the progress file of `workspace` up to date:
    `PipelineState.run_stage` reports each stage's start to it, and `run_stages` each stage's finish or stop. The
    tracker calls `on_stage_finished` with each stage's manifest as soon as the stage finishes, so that a caller can
    print a line per stage while later stages still run.

    Raises:
        ValueError: If `stages` do not follow the run order of `PipelineStageId`.
    """
    state = PipelineState()
    progress_tracker = PipelineProgressTracker(
        stage_ids=[stage.stage_id for stage in stages], workspace=workspace, on_stage_finished=on_stage_finished
    )
    manifests: list[PipelineStageManifest] = []
    stop: PipelineStop | None = None
    for stage in stages:
        if stage.needs_worker_pool:
            worker_pool.start_workers()
        else:
            worker_pool.stop_workers()
        n_candidates_in = state.n_remaining_candidates
        started_at = datetime.datetime.now(datetime.UTC)
        t_start = time.perf_counter()
        try:
            state.run_stage(stage, worker_pool=worker_pool, progress_tracker=progress_tracker)
        except PipelineStopError as error:
            stop = PipelineStop(stage_id=stage.stage_id, reason=str(error))
            progress_tracker.record_run_stop(stage.stage_id)
            break
        duration_sec = time.perf_counter() - t_start
        manifest = PipelineStageManifest.from_stage_run(
            stage=stage,
            n_candidates_in=n_candidates_in,
            n_candidates_out=state.n_remaining_candidates,
            execution_info=PipelineStageExecutionInfo(
                started_at=started_at, duration_sec=duration_sec, n_workers=worker_pool.n_workers
            ),
        )
        workspace.write_manifest(manifest)
        manifests.append(manifest)
        progress_tracker.record_stage_finish(manifest)
    build_details = state.create_build_details(stop=stop)
    workspace.write_build_details_files(build_details.to_files())
    suite_detailed_results_per_series = state.suite_detailed_results_per_series()
    workspace.write_suite_detailed_results_files(
        {
            series_id: detailed_results.to_files()
            for series_id, detailed_results in (suite_detailed_results_per_series or {}).items()
        }
    )
    return PipelineRunResult(
        manifests=tuple(manifests),
        build_details=build_details,
        suite_detailed_results_per_series=suite_detailed_results_per_series,
    )


# ==================================================================================================
#  PipelineRunResult
# ==================================================================================================
@dataclass(frozen=True)
class PipelineRunResult:
    """A `PipelineRunResult` holds the manifests of a run's stages, the run's build details and suite detailed results.

    Attributes:
        manifests: The manifest of each stage that ran to its end, in run order.
        build_details: The run's `BenchmarkSuitesBuildDetails`, which hold the stage that stopped the run, if any.
        suite_detailed_results_per_series: The `BenchmarkSuiteDetailedResults` of the largest suite of each series,
            keyed by the series' `series_id`; ``None`` when the suite detailed results stage did not finish.
    """

    manifests: tuple[PipelineStageManifest, ...]
    build_details: BenchmarkSuitesBuildDetails
    suite_detailed_results_per_series: dict[str, BenchmarkSuiteDetailedResults] | None
