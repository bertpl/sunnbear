"""``python -m sunnbear._core.benchmark.suites.pipeline`` runs the pipeline over the shipped formulas:

- it writes into the ``--workspace`` directory with ``--n-workers`` workers, at the fidelity of ``--fidelity``;
- it prints each stage's counts of candidates, the rejections per formula, and the stage that stops the run;
- it exits normally when no stage stops it;
- it passes ``--draft-selection`` on to `run_pipeline`;
- it refuses to run without a workspace.
"""

import re
import runpy
import sys

import pytest

from sunnbear._core.benchmark.suites.pipeline import runner
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStageId, PipelineStageManifest
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity
from sunnbear._core.benchmark.suites.pipeline.runner import PipelineRunResult
from sunnbear._core.benchmark.suites.pipeline.state import PipelineState
from sunnbear._core.problems.core import FormulaRegistry

_PIPELINE_PACKAGE = "sunnbear._core.benchmark.suites.pipeline"
# Suite selection stops the run of the first test, so these stages are the ones that run to their end.
_FINISHED_STAGE_IDS = list(PipelineStageId)[: list(PipelineStageId).index(PipelineStageId.SUITE_SELECTION)]


def _run_pipeline_command(monkeypatch: pytest.MonkeyPatch, args: list[str]) -> None:
    """Run the pipeline package as ``python -m`` runs it, with `args` as its command-line arguments.

    A test that imports every sunnbear module may have imported the package's `__main__` module in this process;
    that module is removed from `sys.modules` first, because `runpy` warns when it finds the module there.
    """
    monkeypatch.setattr(sys, "argv", ["pipeline", *args])
    monkeypatch.delitem(sys.modules, f"{_PIPELINE_PACKAGE}.__main__", raising=False)
    runpy.run_module(_PIPELINE_PACKAGE, run_name="__main__")


@pytest.mark.only_with_numba_jit
def test_the_command_runs_every_stage_into_the_given_workspace(tmp_path, monkeypatch, capsys):
    """At LOW fidelity, the command writes each stage's manifest into the workspace with the given number of workers,
    until suite selection stops the run, because the test's candidates are too few for 2 benchmark suites.
    Characterization runs at the settings of `PipelineFidelity.LOW`.

    It prints 1 line per stage that ran to its end, in run order, with its counts of candidates, then validation's
    rejections per formula, then the stop, and exits with status 1."""
    # --- arrange ----------------------
    # The command runs over every registered formula. The test keeps only the shipped formulas whose numbers start with
    # (1, 4, 2), because validation runs solves at every tuple of the shipped tuple set's largest size for each
    # candidate that passes its earlier checks, which makes a run over every formula slow.
    formulas = tuple(formula for formula in FormulaRegistry.formulas() if formula.number[:3] == (1, 4, 2))
    monkeypatch.setattr(FormulaRegistry, "formulas", lambda: formulas)

    # --- act --------------------------
    with pytest.raises(SystemExit) as exc_info:
        _run_pipeline_command(monkeypatch, ["--workspace", str(tmp_path), "--n-workers", "3", "--fidelity", "low"])

    # --- assert -----------------------
    assert exc_info.value.code == 1
    [*printed_lines, stop_line] = capsys.readouterr().out.splitlines()
    stage_lines, rejection_lines = printed_lines[: len(_FINISHED_STAGE_IDS)], printed_lines[len(_FINISHED_STAGE_IDS) :]
    assert stop_line.startswith(f"{PipelineStageId.SUITE_SELECTION}: stopped: There are ")
    assert stop_line.endswith("fewer than the 128 that 2 benchmark suites of 64 test problems need.")
    assert [line.split(":")[0] for line in stage_lines] == _FINISHED_STAGE_IDS
    assert all(re.fullmatch(r"\w+: \d+ of \d+ candidates kept, in [0-9.]+ s", line) for line in stage_lines)
    # Validation rejects candidates of formulas 1.4.2.x, so the rejection lines start with 1 line that counts the
    # formulas with rejected candidates, followed by 1 line per such formula.
    [count_line, *formula_lines] = rejection_lines
    match = re.fullmatch(
        rf"{PipelineStageId.CANDIDATE_VALIDATION}: formulas with rejected candidates: (\d+) of \d+", count_line
    )
    assert match is not None
    assert len(formula_lines) == int(match.group(1)) > 0
    assert all(re.fullmatch(r"  f[0-9.]+: \d+ of \d+ candidates kept; .+: \d+", line) for line in formula_lines)
    manifests = [
        PipelineStageManifest.model_validate_json((tmp_path / "manifests" / f"{stage_id}.json").read_text())
        for stage_id in _FINISHED_STAGE_IDS
    ]
    assert [manifest.n_workers for manifest in manifests] == [3] * len(_FINISHED_STAGE_IDS)
    assert manifests[-1].parameters == PipelineFidelity.LOW.characterization_settings.to_json_values()


def test_the_command_exits_normally_when_no_stage_stops_the_run(tmp_path, monkeypatch, capsys):
    """When every stage runs to its end, the command prints no stop and returns without an exit status; the test
    replaces the run by one that ran no stage, because the shipped formulas take long to fill the benchmark suites."""
    # --- arrange ----------------------
    monkeypatch.setattr(
        runner,
        "run_pipeline",
        lambda **_kwargs: PipelineRunResult(
            manifests=(), build_details=PipelineState().create_build_details(), suite_detailed_results_per_series=None
        ),
    )

    # --- act --------------------------
    _run_pipeline_command(monkeypatch, ["--workspace", str(tmp_path)])

    # --- assert -----------------------
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(
    "draft_selection_args, use_draft_selection", [([], False), (["--draft-selection"], True)], ids=["full", "draft"]
)
def test_the_command_passes_the_draft_selection_on(
    tmp_path, monkeypatch, draft_selection_args: list[str], use_draft_selection: bool
):
    """The command passes ``use_draft_selection=True`` to `run_pipeline` with ``--draft-selection``, and ``False``
    without it."""
    # --- arrange ----------------------
    received_run_kwargs = {}

    def record_run(**kwargs) -> PipelineRunResult:
        received_run_kwargs.update(kwargs)
        return PipelineRunResult(
            manifests=(), build_details=PipelineState().create_build_details(), suite_detailed_results_per_series=None
        )

    monkeypatch.setattr(runner, "run_pipeline", record_run)

    # --- act --------------------------
    _run_pipeline_command(monkeypatch, ["--workspace", str(tmp_path), *draft_selection_args])

    # --- assert -----------------------
    assert received_run_kwargs["use_draft_selection"] is use_draft_selection


def test_the_command_requires_a_workspace(monkeypatch, capsys):
    """Without ``--workspace``, the command exits with argparse's usage error, which names the missing option."""
    # --- act --------------------------
    with pytest.raises(SystemExit) as exc_info:
        _run_pipeline_command(monkeypatch, [])

    # --- assert -----------------------
    assert exc_info.value.code == 2
    assert "--workspace" in capsys.readouterr().err
