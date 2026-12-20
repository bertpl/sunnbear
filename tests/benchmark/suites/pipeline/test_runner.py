"""`run_pipeline` runs every stage of the `stages` package, candidate generation first, on the given formulas, and a
draft selection divides suite selection's hours by 10."""

import pytest

from sunnbear._core.benchmark.suites.pipeline import runner
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity
from sunnbear._core.benchmark.suites.pipeline.runner import PipelineRunResult, run_pipeline
from sunnbear._core.benchmark.suites.pipeline.stages import SuiteSelectionStage
from sunnbear._core.benchmark.suites.pipeline.state import PipelineState
from sunnbear._core.problems.core import FormulaRegistry


@pytest.mark.only_with_numba_jit
def test_the_pipeline_runs_every_stage_on_the_candidates_of_the_given_formulas(tmp_path):
    """On example formula 99.802, the pipeline at LOW fidelity runs the stages in run order on the formula's candidates:

    - every candidate that no stage drops reaches characterization;
    - characterization runs at the settings of `PipelineFidelity.LOW`, as its manifest records.

    Suite selection then stops the run, because the candidates are too few for 2 benchmark suites of 64, so suite
    selection writes no manifest.
    """
    # --- arrange ----------------------
    # The example formula 99.802 has few candidates, so the pipeline runs fast on it.
    formulas = [FormulaRegistry.formula_from_number((99, 802))]

    # --- act --------------------------
    # By default `run_pipeline` starts 1 worker per CPU, which would only make the workers wait for CPU, because
    # pytest-xdist already runs 1 test process per CPU. With 2 workers the stages still run in worker processes;
    # with 1 worker they would run in this test's process.
    result = run_pipeline(
        workspace_dir=tmp_path,
        formulas=formulas,
        n_workers=2,
        fidelity=PipelineFidelity.LOW,
    )

    # --- assert -----------------------
    manifests = result.manifests
    stages_before_suite_selection = list(PipelineStageId)[
        : list(PipelineStageId).index(PipelineStageId.SUITE_SELECTION)
    ]
    assert [manifest.stage_id for manifest in manifests] == stages_before_suite_selection
    stop = result.build_details.stop
    assert stop is not None
    assert stop.stage_id == PipelineStageId.SUITE_SELECTION
    assert stop.reason.endswith("fewer than the 128 that 2 benchmark suites of 64 test problems need.")
    n_candidates = sum(len(formula.build_all_candidates()) for formula in formulas)
    assert manifests[0].n_candidates_out == n_candidates
    assert manifests[2].parameters == PipelineFidelity.LOW.characterization_settings.to_json_values()
    drops = [
        result.build_details.drop_of(candidate.id)
        for formula in formulas
        for candidate in formula.build_all_candidates()
    ]
    assert drops.count(None) == manifests[2].n_candidates_out > 0
    assert sorted(path.name for path in (tmp_path / "manifests").iterdir()) == [
        f"{stage_id}.json" for stage_id in stages_before_suite_selection
    ]
    assert result.suite_detailed_results_per_series is None


@pytest.mark.parametrize("fidelity", list(PipelineFidelity), ids=lambda fidelity: fidelity.name)
@pytest.mark.parametrize("use_draft_selection, divisor", [(False, 1), (True, 10)], ids=["full", "draft"])
def test_a_draft_selection_divides_every_series_hours_by_10(
    tmp_path, monkeypatch, fidelity: PipelineFidelity, use_draft_selection: bool, divisor: int
):
    """Suite selection gets the fidelity's hours of each series, divided by 10 with a draft selection."""
    # --- arrange ----------------------
    # The test replaces `run_stages` by a function that only records the stages that it receives, because the test
    # checks only the hours, and a run of the stages takes long.
    received_stages = []

    def record_stages(_workspace, stages, **_kwargs) -> PipelineRunResult:
        received_stages.extend(stages)
        return PipelineRunResult(
            manifests=(), build_details=PipelineState().create_build_details(), suite_detailed_results_per_series=None
        )

    monkeypatch.setattr(runner, "run_stages", record_stages)

    # --- act --------------------------
    run_pipeline(
        workspace_dir=tmp_path,
        formulas=[FormulaRegistry.formula_from_number((99, 802))],
        n_workers=1,
        fidelity=fidelity,
        use_draft_selection=use_draft_selection,
    )

    # --- assert -----------------------
    [suite_selection_stage] = [stage for stage in received_stages if isinstance(stage, SuiteSelectionStage)]
    assert suite_selection_stage.selection_hours_per_series_id == {
        series_id: hours / divisor for series_id, hours in fidelity.selection_hours_per_series_id.items()
    }
