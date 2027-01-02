"""The precomputed tuples are found by their formula and recipe, and their JSON file has 1 line per recipe."""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamProductGrid, ParamRounding, ParamTable
from sunnbear._core.problems.core.precomputed_param_tuples import (
    PrecomputedParamTuples,
    PrecomputedParamTuplesDeclaration,
    PrecomputedParamTuplesEntry,
)

_GRID = ParamProductGrid(
    axes=(
        ParamAxis("a", 0.0, 9.0, 1.0),
        ParamAxis("b", 0.0, 3.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
    ),
    n_tuples=4,
)
_TABLE = ParamTable(names=("n",), rows=((1,), (5.0,), (20.0,)), n_tuples=2)


def _entry(formula_stable_id, recipe, combination_indices) -> PrecomputedParamTuplesEntry:
    """Return an entry for `recipe`."""
    return PrecomputedParamTuplesEntry(
        formula_stable_id=formula_stable_id,
        recipe_definition=recipe.definition_to_json_values(),
        combination_indices=combination_indices,
    )


_ENTRY_OF_GRID = _entry("id1", _GRID, (0, 5, 54, 59))
_ENTRY_OF_GRID_OF_OTHER_FORMULA = _entry("id2", _GRID, (0, 6, 54, 59))
_ENTRY_OF_TABLE = _entry("id1", _TABLE, (0, 2))
_ENTRIES = (_ENTRY_OF_GRID_OF_OTHER_FORMULA, _ENTRY_OF_TABLE, _ENTRY_OF_GRID)


def test_the_file_has_1_line_per_entry_in_an_order_that_does_not_depend_on_the_input():
    """The file holds the entries, 1 line each, whatever order they are in."""
    # --- act --------------------------
    files = PrecomputedParamTuplesDeclaration.to_files(PrecomputedParamTuples(entries=_ENTRIES))
    files_of_reversed_entries = PrecomputedParamTuplesDeclaration.to_files(
        PrecomputedParamTuples(entries=tuple(reversed(_ENTRIES)))
    )

    # --- assert -----------------------
    assert files == files_of_reversed_entries
    first_line, *lines, last_line = files["precomputed_param_tuples.json"].decode().splitlines()
    assert (first_line, len(lines), last_line) == ("[", 3, "]")


def test_an_entry_read_from_the_file_is_found_by_its_formula_and_recipe():
    """An entry is found for its recipe of its formula, and not for another formula, for a formula without a stable id,
    or for another `n_tuples` or other axes."""
    # --- arrange ----------------------
    files = PrecomputedParamTuplesDeclaration.to_files(PrecomputedParamTuples(entries=_ENTRIES))

    # --- act --------------------------
    precomputed_param_tuples = PrecomputedParamTuplesDeclaration.from_files(files)

    # --- assert -----------------------
    assert len(precomputed_param_tuples.entries) == 3
    assert precomputed_param_tuples.find("id1", _GRID) == _ENTRY_OF_GRID
    assert precomputed_param_tuples.find("id2", _GRID) == _ENTRY_OF_GRID_OF_OTHER_FORMULA
    assert precomputed_param_tuples.find("id1", _TABLE) == _ENTRY_OF_TABLE
    assert precomputed_param_tuples.find("id2", _TABLE) is None
    assert precomputed_param_tuples.find(None, _GRID) is None
    assert precomputed_param_tuples.find("id1", ParamProductGrid(axes=_GRID.axes, n_tuples=5)) is None
    assert precomputed_param_tuples.find("id1", ParamProductGrid(axes=_GRID.axes[::-1], n_tuples=4)) is None
