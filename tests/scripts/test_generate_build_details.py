"""`scripts/generate_benchmark_suites_build_details.py` passes ``--draft-selection`` on to `run_pipeline`, and records
it beside the fidelity in the artifact's manifest."""

import sys
from types import ModuleType, SimpleNamespace

import pytest

from sunnbear._core.artifacts import ArtifactStore
from sunnbear._core.benchmark.suites.pipeline.runner import PipelineRunResult
from sunnbear._core.benchmark.suites.pipeline.state import PipelineState


@pytest.mark.parametrize(
    "draft_selection_args, use_draft_selection", [([], False), (["--draft-selection"], True)], ids=["full", "draft"]
)
def test_the_manifest_records_the_fidelity_and_the_draft_selection(
    build_details_script: ModuleType,
    tmp_path,
    monkeypatch,
    draft_selection_args: list[str],
    use_draft_selection: bool,
):
    """With and without ``--draft-selection``, the script passes the flag to `run_pipeline`, and the manifest's
    ``generated_by`` records the flag beside the fidelity."""
    # --- arrange ----------------------
    # The test replaces `run_pipeline`, `ArtifactStore.save` and `ArtifactStore.load_manifest`, so that the script
    # runs no stage and neither reads nor writes the artifact store; the test checks only what the script passes on.
    received_run_kwargs = {}
    received_generated_by = {}

    def record_run(**kwargs) -> PipelineRunResult:
        received_run_kwargs.update(kwargs)
        return PipelineRunResult(
            manifests=(), build_details=PipelineState().create_build_details(), suite_detailed_results_per_series=None
        )

    def record_save(cls, declaration_cls, data, *, generated_by, **_kwargs) -> SimpleNamespace:
        received_generated_by.update(generated_by)
        return SimpleNamespace(short_identity="benchmark_suites_build_details@test")

    monkeypatch.setattr(build_details_script, "run_pipeline", record_run)
    monkeypatch.setattr(ArtifactStore, "save", classmethod(record_save))
    monkeypatch.setattr(
        ArtifactStore, "load_manifest", classmethod(lambda cls, declaration_cls: SimpleNamespace(content_hash="x"))
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["script", "--workspace", str(tmp_path), "--fidelity", "medium", "--no-publish", *draft_selection_args],
    )

    # --- act --------------------------
    build_details_script.main()

    # --- assert -----------------------
    assert received_run_kwargs["use_draft_selection"] is use_draft_selection
    assert received_generated_by["arguments"] == {
        "fidelity": "MEDIUM",
        "use_draft_selection": use_draft_selection,
        "n_workers": None,
    }
