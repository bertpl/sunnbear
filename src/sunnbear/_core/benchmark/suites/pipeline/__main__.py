"""Run the benchmark suite pipeline over the shipped formulas, into the workspace directory given by ``--workspace``.

From the repository root, maintainers run it into a folder under `script_outputs/`::

    uv run python -m sunnbear._core.benchmark.suites.pipeline --workspace script_outputs/pipeline

The workspace has no default directory, because the shipped package cannot assume that the repository's folders exist.
The candidates are characterized by the solves of the built-in solver configs whose role marks them for characterizing
test problems.

The command also takes these optional flags:

- ``--n-workers`` sets the number of worker processes that the stages share;
- ``--fidelity`` sets the `PipelineFidelity`, by the member's name in lower case; the default is ``low``, the fidelity
  for a quick rerun;
- ``--draft-selection`` gives suite selection a tenth of the fidelity's hours, for a run whose benchmark suites are not
  used, as `run_pipeline` describes for `use_draft_selection`.

As each stage finishes, the command prints 1 line for it: the number of candidates that it received and kept, and its
run time.

stdout is line-buffered, so that a redirected log shows each line as it is printed, including the progress rows that
suite selection's max-div searches print. While the run goes on, the workspace's ``progress.json`` holds each
stage's progress and the running stage's estimated remaining time.

After the run, for each stage that ran to its end and rejected candidates as invalid, the command prints:

- the stage's id, then the number of formulas with rejected candidates;
- One line per such formula, with its counts of kept candidates and of rejections per reason.

When a stage stops the run, for example because suite selection finds too few candidates for 2 benchmark suites of the
smallest size, the command then prints that stage's id and the reason, and exits with status 1.
"""

import argparse
from pathlib import Path

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.stdout import use_line_buffered_stdout

from .cli_output import print_rejection_summaries, print_stage_line, print_stop
from .fidelity import PipelineFidelity
from .runner import run_pipeline


def main() -> None:
    """Parse the command line, run the pipeline, and print what each stage kept and rejected.

    If a stage stopped the run, print that stage and why, and exit with status 1.
    """
    use_line_buffered_stdout()
    parser = argparse.ArgumentParser(
        prog="python -m sunnbear._core.benchmark.suites.pipeline",
        description="Run the benchmark suite pipeline over the shipped formulas.",
    )
    parser.add_argument("--workspace", type=Path, required=True, help="directory for the outputs of the stages")
    parser.add_argument("--n-workers", type=int, help="number of worker processes (default: 1 per logical CPU)")
    PipelineFidelity.add_cli_argument(parser)
    parser.add_argument(
        "--draft-selection",
        action="store_true",
        dest="use_draft_selection",
        help="give suite selection a tenth of the fidelity's hours",
    )
    args = parser.parse_args()

    result = run_pipeline(
        workspace_dir=args.workspace,
        formulas=FormulaRegistry.formulas(),
        n_workers=args.n_workers,
        fidelity=PipelineFidelity.from_cli_name(args.fidelity),
        use_draft_selection=args.use_draft_selection,
        on_stage_finished=print_stage_line,
    )
    print_rejection_summaries(result.build_details)
    if result.build_details.stop is not None:
        print_stop(result.build_details.stop)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
