"""Update the precomputed data of the shipped formulas: the tuples of every `ParamSubsetGrid`.

The maintainer runs this script, through ``make precomputed-data``, after adding or changing a `ParamSubsetGrid` of a
shipped formula, and then commits the changed file. The script:

- lets max-div pick the tuples of each subset grid that the file `PRECOMPUTED_PARAM_GRID_SUBSETS_PATH` lacks;
- removes the subsets that no shipped recipe has any more;
- keeps the tuples of all other subsets as they are, because max-div can pick slightly different ones on another
  platform;
- with ``--recompute-all``, picks the tuples of every subset again, which takes 1 to 2 minutes. This is needed after a
  change to the selection itself, such as another number of iterations or another version of max-div, because the file
  doesn't show that it was written before such a change.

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
        "--recompute-all", action="store_true", help="compute all data again, not only what is missing or stale"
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
        PRECOMPUTED_PARAM_GRID_SUBSETS_PATH, shipped_subset_grids, needs_recompute_all=args.recompute_all
    )


def update_precomputed_param_grid_subsets(
    path: Path, subset_grids: Iterable[ParamSubsetGrid], *, needs_recompute_all: bool
) -> None:
    """Write the tuples of these subset grids, and no others, to the file, and print how many tuples were picked.

    Args:
        path: The file to update, which may not exist yet.
        subset_grids: The recipes whose tuples the file holds after the update.
        needs_recompute_all: Whether max-div picks the tuples of every recipe, also of those that the file has.
    """
    # --- find what is missing -------------------
    # recipes with the same spec share 1 entry
    subset_grids_by_spec = {subset_grid.subset_spec: subset_grid for subset_grid in subset_grids}
    if path.exists():
        old_subsets_by_spec = {subset.subset_spec: subset for subset in load_precomputed_param_grid_subsets(path)}
    else:
        old_subsets_by_spec = {}
    missing_subset_grids = [
        subset_grid
        for spec, subset_grid in subset_grids_by_spec.items()
        if needs_recompute_all or spec not in old_subsets_by_spec
    ]

    # --- pick the missing tuples ----------------
    new_subsets = []
    if missing_subset_grids:
        # the processes of the pool load the compiled functions of max-div from the disk
        max_div.numba_precompile()
        with ProcessPoolExecutor() as pool:
            for subset_grid, tuple_indices in zip(
                missing_subset_grids, pool.map(ParamSubsetGrid.pick_tuple_indices, missing_subset_grids), strict=True
            ):
                new_subsets.append(PrecomputedParamGridSubset(axes=subset_grid.axes, tuple_indices=tuple_indices))

    # --- write the file -------------------------
    subsets_by_spec = {spec: subset for spec, subset in old_subsets_by_spec.items() if spec in subset_grids_by_spec}
    subsets_by_spec |= {subset.subset_spec: subset for subset in new_subsets}
    write_precomputed_param_grid_subsets(path, subsets_by_spec.values())
    print(
        f"{path.name}: {len(subsets_by_spec)} subsets, {len(new_subsets)} of them picked now; "
        f"{len(old_subsets_by_spec.keys() - subset_grids_by_spec.keys())} removed"
    )


if __name__ == "__main__":
    main()
