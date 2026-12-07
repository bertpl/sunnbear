"""This module prints what the pipeline's command-line entry points report about a run, the same way in each of them.

The entry points are `__main__` and the maintainers' script that generates the shipped build details. Each first
calls `use_line_buffered_stdout`, then prints:

- 1 line per stage as soon as the stage finishes, by passing `print_stage_line` to `run_pipeline`;
- after the run, the rejections per formula of each finished stage, with `print_rejection_summaries`;
- the stage that stopped the run, if any, with `print_stop`.
"""

import io
import sys

from .core import PipelineStageManifest, PipelineStop
from .state import BenchmarkSuitesBuildDetails


def use_line_buffered_stdout() -> None:
    """Make stdout write each line as it is printed, also when it is redirected to a file.

    A redirected stdout is block-buffered by default, so a log file of a long run would show the stage lines, and the
    progress rows of suite selection's max-div searches, only once a block fills up. A stdout that is not a
    `io.TextIOWrapper` is left as it is.
    """
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(line_buffering=True)


def print_stage_line(manifest: PipelineStageManifest) -> None:
    """Print the stage's id, the numbers of candidates that it received and kept, and its run time."""
    print(
        f"{manifest.stage_id}: {manifest.n_candidates_out} of {manifest.n_candidates_in} candidates kept, "
        f"in {manifest.duration_sec:.2f} s"
    )


def print_rejection_summaries(build_details: BenchmarkSuitesBuildDetails) -> None:
    """Print, for each finished stage that rejected candidates, its rejections per formula.

    Each such stage gets 1 line with its id and its number of formulas with rejected candidates, followed by 1 line per
    such formula, with its counts of kept candidates and of rejections per reason.
    """
    for stage_id in build_details.finished_stage_ids:
        rejections = build_details.rejections_per_formula(stage_id)
        if rejections:
            n_formulas = build_details.candidate_counts(stage_id).height
            print(f"{stage_id}: formulas with rejected candidates: {len(rejections)} of {n_formulas}")
            for formula_id, n_candidates, n_kept, n_rejected_per_reason in rejections:
                reasons = ", ".join(f"{reason}: {n}" for reason, n in n_rejected_per_reason.items())
                print(f"  {formula_id}: {n_kept} of {n_candidates} candidates kept; {reasons}")


def print_stop(stop: PipelineStop) -> None:
    """Print the id of the stage that stopped the run, and the reason."""
    print(f"{stop.stage_id}: stopped: {stop.reason}")
