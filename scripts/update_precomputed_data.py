"""Update the precomputed data of the shipped formulas: the tuples of every `ParamSubsetGrid`.

A `ParamSubsetGrid` is a recipe whose parameter tuples are an evenly spread subset of a grid, which the library max-div
picks.

The maintainer runs this script, through ``make precomputed-data``, after adding or changing a `ParamSubsetGrid` of a
shipped formula, and then commits the changed file. The script:

- lets max-div pick the tuples of each `ParamSubsetGrid` whose subset is missing from the file
  `PRECOMPUTED_PARAM_GRID_SUBSETS_PATH`;
- removes the subsets that no shipped recipe has anymore;
- keeps the tuples of all other subsets as they are, because max-div can pick slightly different ones on another
  platform;
- with ``--recompute-all``, picks the tuples of every subset again, which takes 1 to 2 minutes. The option is needed
  after a change to the selection itself, such as another number of iterations or another version of max-div, because
  the script cannot tell from the file how its tuples were picked.

Usage:

    make precomputed-data
    make precomputed-data RECOMPUTE_ALL=1
"""

import argparse
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import max_div

from sunnbear._core.problems.catalog import PRECOMPUTED_PARAM_GRID_SUBSETS_PATH
from sunnbear._core.problems.core import FormulaRegistry, ParamSubsetGrid
from sunnbear._core.problems.core.params import (
    PrecomputedParamGridSubset,
    load_precomputed_param_grid_subsets,
    write_precomputed_param_grid_subsets,
)
from sunnbear._core.utils.class_origin import is_sunnbear_module


def main() -> None:
    """Update the precomputed data of the shipped formulas, and print what changed."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--recompute-all",
        action="store_true",
        dest="needs_recompute_all",
        help="pick all tuples, also those that the file already holds",
    )
    args = parser.parse_args()
    shipped_subset_grids = [
        recipe
        for formula in FormulaRegistry.formulas()
        if is_sunnbear_module(type(formula).__module__)
        for recipe in formula.recipes()
        if isinstance(recipe, ParamSubsetGrid)
    ]
    update_precomputed_param_grid_subsets(
        PRECOMPUTED_PARAM_GRID_SUBSETS_PATH, shipped_subset_grids, needs_recompute_all=args.needs_recompute_all
    )


def update_precomputed_param_grid_subsets(
    path: Path, subset_grids: Iterable[ParamSubsetGrid], *, needs_recompute_all: bool
) -> None:
    """Store exactly the tuples of these subset grids in the file, and print how many subsets were picked and removed.

    Args:
        path: The file to update, which may not exist yet.
        subset_grids: The recipes whose tuples the file holds after the update.
        needs_recompute_all: Whether max-div picks the tuples of every recipe, also where the file already holds them.
    """
    # --- find what to compute -------------------
    # recipes with the same spec share 1 entry
    subset_grids_by_spec = {subset_grid.subset_spec: subset_grid for subset_grid in subset_grids}
    if path.exists():
        old_subsets_by_spec = {subset.subset_spec: subset for subset in load_precomputed_param_grid_subsets(path)}
    else:
        old_subsets_by_spec = {}
    subset_grids_to_compute = [
        subset_grid
        for spec, subset_grid in subset_grids_by_spec.items()
        if needs_recompute_all or spec not in old_subsets_by_spec
    ]

    # --- pick the tuples ------------------------
    picked_subsets = []
    if subset_grids_to_compute:
        # compile the functions of max-div once here, so that the processes of the pool load them from the disk cache
        max_div.numba_precompile()
        with ProcessPoolExecutor() as pool:
            for subset_grid, tuple_indices in zip(
                subset_grids_to_compute,
                pool.map(ParamSubsetGrid.pick_tuple_indices, subset_grids_to_compute),
                strict=True,
            ):
                picked_subsets.append(PrecomputedParamGridSubset(axes=subset_grid.axes, tuple_indices=tuple_indices))

    # --- write the file -------------------------
    subsets_by_spec = {spec: subset for spec, subset in old_subsets_by_spec.items() if spec in subset_grids_by_spec}
    subsets_by_spec |= {subset.subset_spec: subset for subset in picked_subsets}
    write_precomputed_param_grid_subsets(path, subsets_by_spec.values())
    print(
        f"{path.name}: {len(subsets_by_spec)} subsets, {len(picked_subsets)} of them picked now; "
        f"{len(old_subsets_by_spec.keys() - subset_grids_by_spec.keys())} removed"
    )


if __name__ == "__main__":
    main()
