"""`run_pipeline` runs every stage of the `stages` package, candidate generation first, on the given formulas."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.core import PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.diversity_features import FeatureFidelity
from sunnbear._core.benchmark.suites.pipeline.mode import PipelineMode
from sunnbear._core.benchmark.suites.pipeline.runner import run_pipeline
from sunnbear._core.benchmark.suites.pipeline.stages import DEFAULT_SPACING_POOL_SIZE_RATIO, SuiteSelectionStage
from sunnbear._core.problems.core import FormulaRegistry


@pytest.mark.only_with_numba_jit
def test_the_pipeline_runs_every_stage_on_the_candidates_of_the_given_formulas(tmp_path):
    """On example formula 99.802, the pipeline in draft mode runs the stages in run order on the formula's candidates:

    - every candidate that no stage drops reaches fine characterization;
    - spacing runs with its default target number of kept candidates, as in production mode;
    - coarse and fine characterization run at their draft fidelities, as their manifests record.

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
        mode=PipelineMode.DRAFT,
    )

    # --- assert -----------------------
    manifests = result.manifests
    assert [manifest.stage_id for manifest in manifests] == list(PipelineStageId)[:-1]
    stop = result.build_details.stop
    assert stop is not None
    assert stop.stage_id == PipelineStageId.SUITE_SELECTION
    assert stop.reason.endswith("fewer than the 128 that 2 benchmark suites of 64 test problems need.")
    n_candidates = sum(len(formula.build_all_candidates()) for formula in formulas)
    assert manifests[0].n_candidates_out == n_candidates
    assert manifests[2].parameters == {"fidelity": FeatureFidelity.COARSE_DRAFT.name}
    assert manifests[3].parameters == {
        f"target_n_kept_candidates_{tier.value.lower()}": DEFAULT_SPACING_POOL_SIZE_RATIO * count
        for tier, count in SuiteSelectionStage.largest_suite_tier_counts().items()
    }
    assert manifests[4].parameters == {"fidelity": FeatureFidelity.FINE_DRAFT.name}
    drops = [
        result.build_details.drop_of(candidate.id)
        for formula in formulas
        for candidate in formula.build_all_candidates()
    ]
    assert drops.count(None) == manifests[4].n_candidates_out > 0
    assert sorted(path.name for path in (tmp_path / "manifests").iterdir()) == [
        f"{stage_id}.json" for stage_id in list(PipelineStageId)[:-1]
    ]
