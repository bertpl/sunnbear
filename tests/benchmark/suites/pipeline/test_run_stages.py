"""The tests of `run_stages` check that:

- the stages run in order on 1 state, and each stage's manifest is written into the workspace and counts its
  candidates;
- a rerun replaces the manifests and leaves no temporary files;
- stages out of run order are refused;
- a stage that raises `PipelineStopError` ends the run, which returns the stop with the earlier stages' manifests;
- the progress file records each finished stage and the stage that stopped the run, and each finished stage's
  manifest reaches `on_stage_finished` before the next stage starts;
- a stage that runs tasks in the worker pool gives the same information with 1 or 2 workers;
- the pool's workers run only during the stages that need them;
- a run whose every stage finishes writes the suite detailed results of each series into the workspace.
"""

import multiprocessing
import os
from dataclasses import dataclass

import pytest

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteDetailedResults
from sunnbear._core.benchmark.suites.pipeline.core import (
    PipelineProgressTracker,
    PipelineStage,
    PipelineStageId,
    PipelineStageManifest,
    PipelineStageStatus,
    PipelineStop,
    PipelineStopError,
    PipelineWorkspace,
)
from sunnbear._core.benchmark.suites.pipeline.runner import run_stages
from sunnbear._core.benchmark.suites.pipeline.state import (
    CandidateGenerationStateAccessor,
    CandidateValidationStateAccessor,
    CharacterizationStateAccessor,
    IntervalBounds,
    PipelineStateAccessor,
)
from sunnbear._core.problems.core import CRange
from sunnbear._core.utils.worker_pool import WorkerPool
from tests.benchmark.suites.pipeline.example_states import ExampleStage, example_problem_ids

# A pool with 1 worker runs its tasks in this process and needs no with block.
_IN_PROCESS_WORKER_POOL = WorkerPool(n_workers=1)
_PROBLEM_IDS = example_problem_ids(3)


class _ExampleGenerationStage(PipelineStage[CandidateGenerationStateAccessor]):
    """`_ExampleGenerationStage` adds 3 example candidates."""

    stage_id = PipelineStageId.CANDIDATE_GENERATION
    needs_worker_pool = False

    def run(
        self,
        state_accessor: CandidateGenerationStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Add the candidates, each on ``[-1, 1]``."""
        state_accessor.add_candidates(dict.fromkeys(_PROBLEM_IDS, IntervalBounds(a=-1.0, b=1.0)))


@dataclass(frozen=True)
class _ExampleCRangeTask:
    """`_ExampleCRangeTask` computes the c-range ``[-n, n]`` of each candidate's position ``n``, in a worker."""

    positions: tuple[int, ...]

    def run(self) -> list[CRange]:
        """Return each position's c-range, in order."""
        return [CRange(c_min=-float(position), c_max=float(position)) for position in self.positions]


class _ExampleValidationStage(PipelineStage[CandidateValidationStateAccessor]):
    """`_ExampleValidationStage` rejects the first candidate, and stores a c-range from tasks for the others."""

    stage_id = PipelineStageId.CANDIDATE_VALIDATION
    needs_worker_pool = True

    @property
    def parameters(self) -> dict[str, int]:
        """Return an example parameter."""
        return {"n_rejected": 1}

    def run(
        self,
        state_accessor: CandidateValidationStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Reject the first candidate; compute the c-range of the n-th candidate in a task, as ``[-n, n]``."""
        [rejected_problem_id, *kept_problem_ids] = state_accessor.remaining_problem_ids
        state_accessor.reject(rejected_problem_id, "example_reason")
        batches = worker_pool.split_into_batches(list(range(1, len(kept_problem_ids) + 1)), group_key=lambda n: n)
        tasks = {batch_idx: _ExampleCRangeTask(positions=tuple(batch)) for batch_idx, batch in enumerate(batches)}
        c_range_by_position = {}
        for batch_idx, c_ranges in worker_pool.run(tasks):
            c_range_by_position.update(zip(batches[batch_idx], c_ranges, strict=True))
        state_accessor.set_c_ranges(
            {problem_id: c_range_by_position[idx + 1] for idx, problem_id in enumerate(kept_problem_ids)}
        )


class _ExampleStoppingStage(PipelineStage[CharacterizationStateAccessor]):
    """`_ExampleStoppingStage` stops the run, as a stage does when its candidates cannot give a valid result."""

    stage_id = PipelineStageId.CHARACTERIZATION
    needs_worker_pool = False

    def run(
        self,
        state_accessor: CharacterizationStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Raise `PipelineStopError`, which names the number of candidates."""
        raise PipelineStopError(f"{len(state_accessor.remaining_problem_ids)} candidates are too few.")


@dataclass(frozen=True)
class _ExampleProcessIdTask:
    """`_ExampleProcessIdTask` returns the id of the process that runs it."""

    def run(self) -> int:
        """Return the id of this process."""
        return os.getpid()


class _ExampleWorkerRecordingStage(ExampleStage):
    """An `_ExampleWorkerRecordingStage` records the worker processes at its start, and runs a task if it needs them.

    Attributes:
        worker_process_ids_at_start: The ids of the worker processes that were running when the stage started.
        task_process_id: The id of the process that ran the stage's task; ``None`` if the stage needs no worker pool.
    """

    def __init__(self, stage_id: PipelineStageId, *, needs_worker_pool: bool) -> None:
        """Create the stage of `stage_id` for the example candidates."""
        super().__init__(stage_id, _PROBLEM_IDS)
        self.needs_worker_pool = needs_worker_pool
        self.worker_process_ids_at_start: set[int | None] = set()
        self.task_process_id: int | None = None

    def run(
        self,
        state_accessor: PipelineStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Record the worker processes, run the task, and write the stage's example information."""
        self.worker_process_ids_at_start = {process.pid for process in multiprocessing.active_children()}
        if self.needs_worker_pool:
            [(_, self.task_process_id)] = worker_pool.run({0: _ExampleProcessIdTask()})
        super().run(state_accessor, worker_pool=worker_pool, progress_tracker=progress_tracker)


def test_the_stages_run_in_order_and_their_manifests_are_written(tmp_path):
    """Each manifest file holds its stage's manifest, which counts the candidates at the stage's start and end and
    records its parameters; the run's build details hold the stages' information. Each manifest reaches
    `on_stage_finished` as its stage finishes, and the progress file records both stages as finished."""
    # --- arrange ----------------------
    finished_manifests = []

    # --- act --------------------------
    result = run_stages(
        PipelineWorkspace(tmp_path),
        [_ExampleGenerationStage(), _ExampleValidationStage()],
        worker_pool=_IN_PROCESS_WORKER_POOL,
        on_stage_finished=finished_manifests.append,
    )

    # --- assert -----------------------
    assert result.build_details.stop is None
    for manifest in result.manifests:
        manifest_file = tmp_path / "manifests" / f"{manifest.stage_id}.json"
        assert PipelineStageManifest.model_validate_json(manifest_file.read_text()) == manifest
    generation_manifest, validation_manifest = result.manifests
    assert (generation_manifest.n_candidates_in, generation_manifest.n_candidates_out) == (0, 3)
    assert (validation_manifest.n_candidates_in, validation_manifest.n_candidates_out) == (3, 2)
    assert (generation_manifest.parameters, validation_manifest.parameters) == ({}, {"n_rejected": 1})
    assert result.build_details.c_ranges() == {
        _PROBLEM_IDS[1]: CRange(c_min=-1.0, c_max=1.0),
        _PROBLEM_IDS[2]: CRange(c_min=-2.0, c_max=2.0),
    }
    assert finished_manifests == list(result.manifests)
    progress = PipelineWorkspace(tmp_path).read_progress()
    assert [(stage.stage_id, stage.status, stage.n_candidates_out) for stage in progress.stages] == [
        (PipelineStageId.CANDIDATE_GENERATION, PipelineStageStatus.FINISHED, 3),
        (PipelineStageId.CANDIDATE_VALIDATION, PipelineStageStatus.FINISHED, 2),
    ]


def test_a_rerun_replaces_the_manifests_and_leaves_no_temporary_files(tmp_path):
    """A second run into the same workspace replaces every manifest and the build details of the first run, and leaves
    only the final files."""
    # --- arrange ----------------------
    workspace = PipelineWorkspace(tmp_path)
    run_stages(workspace, [_ExampleGenerationStage(), _ExampleValidationStage()], worker_pool=_IN_PROCESS_WORKER_POOL)

    # --- act --------------------------
    second_manifests = run_stages(
        workspace, [_ExampleGenerationStage(), _ExampleValidationStage()], worker_pool=_IN_PROCESS_WORKER_POOL
    ).manifests

    # --- assert -----------------------
    stage_ids = [PipelineStageId.CANDIDATE_GENERATION, PipelineStageId.CANDIDATE_VALIDATION]
    assert [
        PipelineStageManifest.model_validate_json((tmp_path / "manifests" / f"{stage_id}.json").read_text())
        for stage_id in stage_ids
    ] == list(second_manifests)
    build_details_files = [
        "c_ranges.parquet",
        "candidate_registry.parquet",
        "interval_bounds.parquet",
        "run.json",
        "storage.json",
    ]
    assert sorted(path.relative_to(tmp_path).as_posix() for path in tmp_path.rglob("*.*")) == [
        *(f"benchmark_suites_build_details/{name}" for name in build_details_files),
        *(f"manifests/{stage_id}.json" for stage_id in stage_ids),
        "progress.json",
    ]


def test_stages_out_of_run_order_are_refused(tmp_path):
    """A run that starts with validation, before candidate generation, is refused."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="the next stage to run is s1_candidate_generation"):
        run_stages(PipelineWorkspace(tmp_path), [_ExampleValidationStage()], worker_pool=_IN_PROCESS_WORKER_POOL)


def test_a_stage_that_raises_a_pipeline_stop_error_ends_the_run(tmp_path):
    """The stopping stage writes no manifest; the result holds the earlier stages' manifests and the stop, with the
    stopping stage's id and the error's message. The progress file records the stopping stage as stopped."""
    # --- act --------------------------
    result = run_stages(
        PipelineWorkspace(tmp_path),
        [_ExampleGenerationStage(), _ExampleValidationStage(), _ExampleStoppingStage()],
        worker_pool=_IN_PROCESS_WORKER_POOL,
    )

    # --- assert -----------------------
    assert [manifest.stage_id for manifest in result.manifests] == [
        PipelineStageId.CANDIDATE_GENERATION,
        PipelineStageId.CANDIDATE_VALIDATION,
    ]
    assert result.build_details.stop == PipelineStop(
        stage_id=PipelineStageId.CHARACTERIZATION, reason="2 candidates are too few."
    )
    assert result.build_details.finished_stage_ids == (
        PipelineStageId.CANDIDATE_GENERATION,
        PipelineStageId.CANDIDATE_VALIDATION,
    )
    assert not (tmp_path / "manifests" / f"{PipelineStageId.CHARACTERIZATION}.json").exists()
    progress = PipelineWorkspace(tmp_path).read_progress()
    assert [stage.status for stage in progress.stages] == [
        PipelineStageStatus.FINISHED,
        PipelineStageStatus.FINISHED,
        PipelineStageStatus.STOPPED,
    ]


def test_a_stage_that_runs_tasks_in_the_worker_pool_gives_the_same_information_with_1_or_2_workers(tmp_path):
    """A stage whose tasks run in this process or in 2 workers stores the same c-ranges; each manifest records its
    run's number of workers."""
    # --- act --------------------------
    results = []
    for n_workers in (1, 2):
        with WorkerPool(n_workers=n_workers) as worker_pool:
            results.append(
                run_stages(
                    PipelineWorkspace(tmp_path / f"{n_workers}_workers"),
                    [_ExampleGenerationStage(), _ExampleValidationStage()],
                    worker_pool=worker_pool,
                )
            )

    # --- assert -----------------------
    in_process_result, worker_processes_result = results
    c_ranges = [result.build_details.c_ranges() for result in results]
    assert c_ranges[0] == c_ranges[1]
    assert (in_process_result.manifests[-1].n_workers, worker_processes_result.manifests[-1].n_workers) == (1, 2)


def test_the_workers_run_only_during_the_stages_that_need_them(tmp_path):
    """The workers keep running between 2 stages that need the worker pool, and stop before a stage that does not."""
    # --- arrange ----------------------
    stages = [
        _ExampleWorkerRecordingStage(stage_id, needs_worker_pool=needs_worker_pool)
        for stage_id, needs_worker_pool in zip(PipelineStageId, [False, True, True, False, True], strict=True)
    ]

    # --- act --------------------------
    with WorkerPool(n_workers=2) as worker_pool:
        run_stages(PipelineWorkspace(tmp_path), stages, worker_pool=worker_pool)

    # --- assert -----------------------
    _, first_stage_needing_pool, second_stage_needing_pool, stage_not_needing_pool, last_stage_needing_pool = stages
    # `start_workers` starts no process: a worker process starts only when a stage runs a task. A stage that needs the
    # pool therefore sees a worker process at its start only if an earlier stage left it running.
    assert first_stage_needing_pool.worker_process_ids_at_start == set()
    assert second_stage_needing_pool.worker_process_ids_at_start == {first_stage_needing_pool.task_process_id}
    assert stage_not_needing_pool.worker_process_ids_at_start == set()
    assert last_stage_needing_pool.worker_process_ids_at_start == set()
    assert last_stage_needing_pool.task_process_id not in {None, os.getpid()}


def test_a_run_whose_every_stage_finishes_writes_the_suite_detailed_results(tmp_path):
    """When every stage writes its example information, the run's result holds the detailed results of the a-series
    and the b-series, and the workspace holds their files, besides the build details."""
    # --- act --------------------------
    result = run_stages(
        PipelineWorkspace(tmp_path),
        [ExampleStage(stage_id, _PROBLEM_IDS) for stage_id in PipelineStageId],
        worker_pool=_IN_PROCESS_WORKER_POOL,
    )

    # --- assert -----------------------
    assert result.build_details.finished_stage_ids == tuple(PipelineStageId)
    assert result.suite_detailed_results_per_series is not None
    assert (
        {
            series_id: BenchmarkSuiteDetailedResults.from_files(files).problem_ids
            for series_id, files in PipelineWorkspace(tmp_path).read_suite_detailed_results_files().items()
        }
        == {series_id: results.problem_ids for series_id, results in result.suite_detailed_results_per_series.items()}
        == {
            "sb-a": frozenset(_PROBLEM_IDS[:1]),
            "sb-b": frozenset(_PROBLEM_IDS[1:]),
        }
    )
