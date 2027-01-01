"""`scripts/update_precomputed_data.py` picks only the tuples that the file lacks, unless it has to pick all again."""

import pytest

from scripts.update_precomputed_data import update_precomputed_param_grid_subsets
from sunnbear._core.problems.core import ParamAxis, ParamSubsetGrid
from sunnbear._core.problems.core.params import (
    PrecomputedParamGridSubset,
    load_precomputed_param_grid_subsets,
    write_precomputed_param_grid_subsets,
)


def _subset_grid(param_name: str) -> ParamSubsetGrid:
    """Return a subset grid whose 2 tuples are the corners of its only axis, which needs no max-div solve."""
    return ParamSubsetGrid(axes=(ParamAxis(param_name, 0.0, 9.0, 1.0),), n_tuples=2)


@pytest.mark.parametrize("needs_recompute_all, tuple_indices_of_kept", [(False, (3, 4)), (True, (0, 9))])
def test_the_update_adds_missing_subsets_and_removes_unused_ones(
    tmp_path, capsys, needs_recompute_all, tuple_indices_of_kept
):
    """The subset that the file lacks is added, and the one that no recipe has is removed. The tuples of a subset that
    the file already has stay as they are, unless all are picked again."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    kept, missing, unused = (_subset_grid(param_name) for param_name in ("a", "b", "c"))
    # max-div would pick the indices 0 and 9
    write_precomputed_param_grid_subsets(
        path, [PrecomputedParamGridSubset(axes=grid.axes, tuple_indices=(3, 4)) for grid in (kept, unused)]
    )

    # --- act --------------------------
    update_precomputed_param_grid_subsets(path, [kept, missing, missing], needs_recompute_all=needs_recompute_all)

    # --- assert -----------------------
    assert load_precomputed_param_grid_subsets(path) == [
        PrecomputedParamGridSubset(axes=kept.axes, tuple_indices=tuple_indices_of_kept),
        PrecomputedParamGridSubset(axes=missing.axes, tuple_indices=(0, 9)),
    ]
    assert "1 removed" in capsys.readouterr().out


def test_the_update_writes_a_new_file(tmp_path):
    """Without a file, the update picks the tuples of every recipe."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    subset_grid = _subset_grid("a")

    # --- act --------------------------
    update_precomputed_param_grid_subsets(path, [subset_grid], needs_recompute_all=False)

    # --- assert -----------------------
    assert load_precomputed_param_grid_subsets(path) == [
        PrecomputedParamGridSubset(axes=subset_grid.axes, tuple_indices=(0, 9))
    ]
