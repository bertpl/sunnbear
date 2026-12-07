"""Generate the shipped (u, v) tuple set and save it as the `mc_tuples` data artifact.

The maintainer runs this script by hand whenever the tuple set is regenerated, never at release
time. The script:

- runs `generate_mc_tuples_with_callback`, which runs the same construction as
  `sunnbear._core.benchmark.generate_mc_tuples`, so that the script can report each size once that size is built;
- prints the arguments of the construction before it starts, so that the log records the arguments even when
  `--no-save` skips saving the set and its manifest;
- prints, as the construction goes, for each size:
  - 1 line with the size's wall time;
  - 1 line per solve of the size, with the size's spread after that solve, as `MCTuplesStats` defines it;
- with `--inspection-dir`, stores each size in that directory as CSV files of its tuples and pickle files of max-div's
  solutions, with their score checkpoints, where `<solve>` is the solve's name, such as `cell_selection`:
  - `size_<size>_<solve>.csv`, after each solve;
  - `size_<size>_<solve>_solution.pkl`, max-div's solution of each solve;
  - `size_<size>.csv`, the size's final tuples;
- prints the spread of every size and the overall score;
- saves the set through `ArtifactStore`, which records in the artifact's manifest the `generate_mc_tuples` call with
  the arguments of the construction, and max-div's version; `--no-save` skips saving the set, for a trial run.

Usage:

    uv run python scripts/generate_mc_tuples.py --iteration-budget-factor 4 --inspection-dir script_outputs/regeneration
"""

import argparse
import dataclasses
import importlib.metadata
import math
import pickle
from pathlib import Path

import numpy as np

from sunnbear._core.artifacts import ArtifactStore
from sunnbear._core.benchmark.mc_tuples import (
    DEFAULT_N_REFINEMENT_CANDIDATES_PER_BASE_TUPLE,
    DEFAULT_N_WORKERS,
    DEFAULT_SEED,
    MCTuplesConstructionSettings,
    MCTuplesDeclaration,
    MCTuplesSize,
    MCTuplesSizeResult,
    MCTuplesStats,
    generate_mc_tuples_with_callback,
)


def main() -> None:
    """Generate the tuple set, print each size and its spread, and save the set as the `mc_tuples` artifact."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--iteration-budget-factor",
        type=float,
        required=True,
        help=(
            "factor on every solve's iterations per worker, as `MCTuplesIterationBudgets` defines them; "
            "a factor of 1 takes about 1 h on a machine with 16 cores at the default --n-workers and candidate counts"
        ),
    )
    parser.add_argument("--n-workers", type=int, default=DEFAULT_N_WORKERS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument(
        "--max-size",
        type=int,
        default=int(max(MCTuplesSize)),
        choices=[int(size) for size in MCTuplesSize],
        help="the largest size to build, for a trial run of the smaller sizes",
    )
    parser.add_argument(
        "--n-cell-selection-candidates-per-free-cell",
        type=int,
        default=None,
        help=(
            "candidate base tuples in each free cell of a size's cell selection, the same at every size; "
            "by default 1 at the largest size and more at the smaller sizes"
        ),
    )
    parser.add_argument(
        "--n-refinement-candidates-per-base-tuple",
        type=int,
        default=DEFAULT_N_REFINEMENT_CANDIDATES_PER_BASE_TUPLE,
        help="candidate base tuples around each new base tuple in each refinement",
    )
    parser.add_argument("--inspection-dir", type=Path, help="directory for the tuples and solutions of each size")
    parser.add_argument(
        "--no-save", action="store_true", dest="is_trial_run", help="do not save the artifact, for a trial run"
    )
    args = parser.parse_args()

    settings = MCTuplesConstructionSettings(
        iteration_budget_factor=args.iteration_budget_factor,
        n_workers=args.n_workers,
        seed=args.seed,
        max_size=MCTuplesSize(args.max_size),
        n_cell_selection_candidates_per_free_cell=args.n_cell_selection_candidates_per_free_cell,
        n_refinement_candidates_per_base_tuple=args.n_refinement_candidates_per_base_tuple,
    )
    arguments = dataclasses.asdict(settings)
    print("Arguments of the construction:")
    for name, value in arguments.items():
        print(f"  {name} = {value}", flush=True)
    tuples = generate_mc_tuples_with_callback(
        settings, on_size_finished=lambda result: report_size(result, args.inspection_dir)
    )

    print("| size | gpq(0.1) u / v / L2 | score |")
    print("|---|---|---|")
    scores = []
    for size in (size for size in MCTuplesSize if size <= tuples.size):
        stats = tuples.first(size).stats()
        scores.append(stats.score)
        print(
            f"| {size} | {stats.gpq_u_fraction:.1%} / {stats.gpq_v_fraction:.1%} / {stats.gpq_l2_fraction:.1%} "
            f"| {stats.score:.1%} |"
        )
    print(f"Overall score, the geomean of the sizes' scores: {math.exp(np.mean(np.log(scores))):.1%}")

    if args.is_trial_run:
        print("Not saved (--no-save).")
    else:
        manifest = ArtifactStore.save(
            MCTuplesDeclaration,
            tuples,
            built_with={"max-div": importlib.metadata.version("max-div")},
            generated_by={"function": "sunnbear._core.benchmark.generate_mc_tuples", "arguments": arguments},
        )
        print(f"Saved {manifest.short_identity}.")


def report_size(result: MCTuplesSizeResult, inspection_dir: Path | None) -> None:
    """Print the size's wall time and its spread after each solve, and store the size in `inspection_dir` if given."""
    print(f"size {int(result.size)}: wall {result.t_wall_sec:.0f} s", flush=True)
    for solve_result in result.solve_results:
        stats = MCTuplesStats(solve_result.tuple_array)
        print(
            f"  after {solve_result.name}: gpq(0.1) u / v / L2 {stats.gpq_u_fraction:.1%} / "
            f"{stats.gpq_v_fraction:.1%} / {stats.gpq_l2_fraction:.1%}, score {stats.score:.1%}",
            flush=True,
        )
    if inspection_dir is not None:
        inspection_dir.mkdir(parents=True, exist_ok=True)
        stem = f"size_{int(result.size)}"
        tuple_array_per_file_stem = {
            f"{stem}_{solve_result.snake_case_name}": solve_result.tuple_array for solve_result in result.solve_results
        }
        tuple_array_per_file_stem[stem] = result.tuples.tuple_array
        for file_stem, tuple_array in tuple_array_per_file_stem.items():
            # Writing 17 significant digits lets `np.loadtxt` read every float64 back exactly.
            np.savetxt(
                inspection_dir / f"{file_stem}.csv", tuple_array, fmt="%.17g", delimiter=",", header="u,v", comments=""
            )
        for solve_result in result.solve_results:
            with (inspection_dir / f"{stem}_{solve_result.snake_case_name}_solution.pkl").open("wb") as file:
                pickle.dump(solve_result.solution, file)


if __name__ == "__main__":
    main()
