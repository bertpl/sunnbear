"""`scripts/update_precomputed_data.py` picks only the tuples that the file lacks, unless it has to pick all again."""

import max_div
import pytest

from scripts.update_precomputed_data import update_precomputed_param_grid_subsets
from sunnbear._core.problems.core import ParamAxis, ParamSubsetGrid
from sunnbear._core.problems.core.params import (
    PrecomputedParamGridSubset,
    load_precomputed_param_grid_subsets,
    write_precomputed_param_grid_subsets,
)


@pytest.fixture(autouse=True)
def no_precompile(monkeypatch):
    """Leave out the compilation of max-div, because picking only the corners of a grid needs no max-div solve.

    The compilation would fail in a test run without JIT. It starts processes that import max-div with JIT disabled, so
    they have plain Python functions where the compilation expects functions that numba can compile.
    """
    monkeypatch.setattr(max_div, "numba_precompile", lambda: None)


@pytest.mark.parametrize("needs_recompute_all, tuple_indices_of_kept_grid", [(False, (3, 4)), (True, (0, 9))])
def test_the_update_adds_missing_subsets_and_removes_unused_ones(
    tmp_path, capsys, needs_recompute_all, tuple_indices_of_kept_grid
):
    """The subset that the file lacks is added, and the one that no recipe has is removed. The tuples of a subset that
    the file already has stay as they are, unless all are picked again."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    # picking the 2 tuples of a grid again would give the corners of its only axis, which are the indices 0 and 9
    kept_grid, missing_grid, unused_grid = (
        ParamSubsetGrid(axes=(ParamAxis(param_name, 0.0, 9.0, 1.0),), n_tuples=2) for param_name in ("a", "b", "c")
    )
    write_precomputed_param_grid_subsets(
        path, [PrecomputedParamGridSubset(axes=grid.axes, tuple_indices=(3, 4)) for grid in (kept_grid, unused_grid)]
    )

    # --- act --------------------------
    update_precomputed_param_grid_subsets(
        path, [kept_grid, missing_grid, missing_grid], needs_recompute_all=needs_recompute_all
    )

    # --- assert -----------------------
    assert load_precomputed_param_grid_subsets(path) == [
        PrecomputedParamGridSubset(axes=kept_grid.axes, tuple_indices=tuple_indices_of_kept_grid),
        PrecomputedParamGridSubset(axes=missing_grid.axes, tuple_indices=(0, 9)),
    ]
    assert "1 removed" in capsys.readouterr().out


def test_the_update_writes_a_new_file(tmp_path):
    """Without a file, the update picks the tuples of every recipe."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    subset_grid = ParamSubsetGrid(axes=(ParamAxis("a", 0.0, 9.0, 1.0),), n_tuples=2)

    # --- act --------------------------
    update_precomputed_param_grid_subsets(path, [subset_grid], needs_recompute_all=False)

    # --- assert -----------------------
    assert load_precomputed_param_grid_subsets(path) == [
        PrecomputedParamGridSubset(axes=subset_grid.axes, tuple_indices=(0, 9))
    ]
