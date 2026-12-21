"""Run the benchmark suite pipeline over the shipped test problems, and save and publish its artifacts.

The artifacts are `benchmark_suites_build_details` and, per series of benchmark suites, the detailed results of its
largest suite, `benchmark_suites_detailed_results_<series id>`, with the series id's hyphens written as underscores.

The maintainer runs this script, through ``make benchmark-suites-build-details``, when the release script reports that
the shipped build details are stale or that a series' detailed results cannot be used, and then commits the artifacts'
manifests. The script:

- runs the pipeline over every registered formula, into the workspace directory given by ``--workspace``, at the
  `PipelineFidelity` given by ``--fidelity``. The default is ``low``, because the benchmark suites that the pipeline
  builds are not shipped yet; a run at a higher fidelity takes several times longer;
- with ``--draft-selection``, cuts the fidelity's hours of suite selection to a tenth, for a run whose benchmark suites
  are not used;
- makes stdout line-buffered, so that a redirected log shows each line as it is printed, including the progress rows
  of suite selection's max-div searches;
- prints the same lines as `__main__` of the pipeline package: 1 line per stage as the stage finishes and, after the
  run, the rejections per formula; while the run goes on, the workspace's ``progress.json`` holds the running stage's
  estimated remaining time and, for suite selection, the timing of each finished search;
- stops with status 1, without saving, when a stage stops the run, because the build details of a stopped run hold no
  benchmark suites;
- saves the build details through `ArtifactStore`, which records in the artifact's manifest from which `mc_tuples`
  artifact and how they were built, including the fidelity and whether the selection was a draft;
- saves each series' detailed results the same way; their manifest records the build details' content hash as an input
  artifact hash, and counted-float's version among the package versions, because the detailed results'
  `solver_flop_cost` is computed with counted-float's flop weights;
- publishes the artifacts' data releases, unless ``--no-publish`` is given for a trial run.

Usage, with the workspace directory under ``script_outputs/``; the default number of worker processes is 1 per logical
CPU:

    make benchmark-suites-build-details
    make benchmark-suites-build-details FIDELITY=high
    make benchmark-suites-build-details DRAFT_SELECTION=1
    make benchmark-suites-build-details N_WORKERS=<number of workers>
"""

import argparse
import importlib.metadata
from pathlib import Path

from sunnbear._core.artifacts import ArtifactStore
from sunnbear._core.benchmark.mc_tuples import MCTuplesDeclaration
from sunnbear._core.benchmark.suites.pipeline import (
    DETAILED_RESULTS_DECLARATION_PER_SERIES,
    BenchmarkSuitesBuildDetailsDeclaration,
    PipelineFidelity,
    run_pipeline,
)
from sunnbear._core.benchmark.suites.pipeline.cli_output import (
    print_rejection_summaries,
    print_stage_line,
    print_stop,
)
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.stdout import use_line_buffered_stdout


def main() -> None:
    """Run the pipeline, then save and publish its build details and each series' detailed results as artifacts."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--workspace", type=Path, required=True, help="directory for the outputs of the stages")
    parser.add_argument("--n-workers", type=int, help="number of worker processes (default: 1 per logical CPU)")
    PipelineFidelity.add_cli_arguments(parser)
    parser.add_argument(
        "--no-publish",
        action="store_true",
        dest="is_publish_skipped",
        help="save the artifact, but publish no data release",
    )
    args = parser.parse_args()

    use_line_buffered_stdout()
    fidelity = PipelineFidelity.from_cli_name(args.fidelity)
    result = run_pipeline(
        workspace_dir=args.workspace,
        formulas=FormulaRegistry.formulas(),
        n_workers=args.n_workers,
        fidelity=fidelity,
        use_draft_selection=args.use_draft_selection,
        on_stage_finished=print_stage_line,
    )
    print_rejection_summaries(result.build_details)
    if result.build_details.stop is not None:
        print_stop(result.build_details.stop)
        print("Not saved: the run stopped.")
        raise SystemExit(1)

    generated_by = {
        "function": "sunnbear._core.benchmark.suites.pipeline.run_pipeline",
        "arguments": {
            "fidelity": fidelity.name,
            "use_draft_selection": args.use_draft_selection,
            "n_workers": args.n_workers,
        },
    }
    build_details_manifest = ArtifactStore.save(
        BenchmarkSuitesBuildDetailsDeclaration,
        result.build_details,
        built_with={package: importlib.metadata.version(package) for package in ("max-div", "snuffled")},
        input_artifact_hashes={MCTuplesDeclaration.name: ArtifactStore.load_manifest(MCTuplesDeclaration).content_hash},
        generated_by=generated_by,
    )
    print(f"Saved {build_details_manifest.short_identity}.")
    for series_id, detailed_results in (result.suite_detailed_results_per_series or {}).items():
        detailed_results_manifest = ArtifactStore.save(
            DETAILED_RESULTS_DECLARATION_PER_SERIES[series_id],
            detailed_results,
            built_with={
                package: importlib.metadata.version(package) for package in ("counted-float", "max-div", "snuffled")
            },
            input_artifact_hashes={BenchmarkSuitesBuildDetailsDeclaration.name: build_details_manifest.content_hash},
            generated_by=generated_by,
        )
        print(f"Saved {detailed_results_manifest.short_identity}.")
    if args.is_publish_skipped:
        print("Not published (--no-publish).")
    else:
        for declaration_cls in (
            BenchmarkSuitesBuildDetailsDeclaration,
            *DETAILED_RESULTS_DECLARATION_PER_SERIES.values(),
        ):
            manifest = ArtifactStore.publish(declaration_cls)
            print(f"Published {manifest.short_identity}; commit its manifest.")


if __name__ == "__main__":
    main()
