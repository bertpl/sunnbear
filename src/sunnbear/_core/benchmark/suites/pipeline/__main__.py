"""Run the benchmark suite pipeline over the shipped formulas, into the workspace directory given by ``--workspace``.

From the repository root, maintainers run it into a folder under `script_outputs/`::

    uv run python -m sunnbear._core.benchmark.suites.pipeline --workspace script_outputs/pipeline

The workspace has no default directory, because the shipped package cannot assume that the repository's folders exist.
The candidates are characterized by the solves of the built-in solver configs whose role marks them for characterizing
test problems.

The command also takes these optional flags:

- ``--n-workers`` sets the number of worker processes that the stages share;
- ``--fidelity`` sets the `PipelineFidelity`, by the member's name in lower case; the default is ``low``, the fidelity
  for a quick rerun.

After the run, the command prints 1 line per stage that ran to its end: the number of candidates that it received and
kept, and its run time. Then, for each such stage that rejected candidates as invalid, it prints:

- the stage's id, then the number of formulas with rejected candidates;
- One line per such formula, with its counts of kept candidates and of rejections per reason.

When a stage stops the run, for example because suite selection finds too few candidates for 2 benchmark suites of the
smallest size, the command then prints that stage's id and the reason, and exits with status 1.
"""

import argparse
from pathlib import Path

from sunnbear._core.problems.core import FormulaRegistry

from .fidelity import PipelineFidelity
from .runner import run_pipeline


def main() -> None:
    """Parse the command line, run the pipeline, and print what each stage kept and rejected.

    If a stage stopped the run, print that stage and why, and exit with status 1.
    """
    parser = argparse.ArgumentParser(
        prog="python -m sunnbear._core.benchmark.suites.pipeline",
        description="Run the benchmark suite pipeline over the shipped formulas.",
    )
    parser.add_argument("--workspace", type=Path, required=True, help="directory for the outputs of the stages")
    parser.add_argument("--n-workers", type=int, help="number of worker processes (default: 1 per logical CPU)")
    parser.add_argument(
        "--fidelity",
        type=str.lower,
        choices=[fidelity.name.lower() for fidelity in PipelineFidelity],
        default=PipelineFidelity.LOW.name.lower(),
        help="how much work the stages do (default: %(default)s)",
    )
    args = parser.parse_args()

    result = run_pipeline(
        workspace_dir=args.workspace,
        formulas=FormulaRegistry.formulas(),
        n_workers=args.n_workers,
        fidelity=PipelineFidelity[args.fidelity.upper()],
    )
    for manifest in result.manifests:
        print(
            f"{manifest.stage_id}: {manifest.n_candidates_out} of {manifest.n_candidates_in} candidates kept, "
            f"in {manifest.duration_sec:.2f} s"
        )
    build_details = result.build_details
    for stage_id in build_details.finished_stage_ids:
        rejections = build_details.rejections_per_formula(stage_id)
        if rejections:
            n_formulas = build_details.candidate_counts(stage_id).height
            print(f"{stage_id}: formulas with rejected candidates: {len(rejections)} of {n_formulas}")
            for formula_id, n_candidates, n_kept, n_rejected_per_reason in rejections:
                reasons = ", ".join(f"{reason}: {n}" for reason, n in n_rejected_per_reason.items())
                print(f"  {formula_id}: {n_kept} of {n_candidates} candidates kept; {reasons}")
    if build_details.stop is not None:
        print(f"{build_details.stop.stage_id}: stopped: {build_details.stop.reason}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
