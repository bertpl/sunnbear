"""The file of precomputed tuples has 1 line per recipe, in a fixed order, and reading it returns these tuples."""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamProductGrid, ParamRounding, ParamTable
from sunnbear._core.problems.core.param_tuple_building import (
    PrecomputedParamTuples,
    find_precomputed_param_tuples,
    load_precomputed_param_tuples,
    write_precomputed_param_tuples,
)

_GRID = ParamProductGrid(
    axes=(
        ParamAxis("a", 0.0, 9.0, 1.0),
        ParamAxis("b", 0.0, 3.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
    ),
    n_tuples=4,
)
_TABLE = ParamTable(names=("n",), rows=((1,), (5.0,), (20.0,)), n_tuples=2)


def _precomputed(formula_stable_id, recipe, combination_indices) -> PrecomputedParamTuples:
    """Return precomputed tuples of `recipe`."""
    return PrecomputedParamTuples(
        formula_stable_id=formula_stable_id,
        recipe_definition=recipe.definition_to_json_values(),
        combination_indices=combination_indices,
    )


_OF_GRID = _precomputed("id1", _GRID, (0, 5, 54, 59))
_OF_GRID_OF_OTHER_FORMULA = _precomputed("id2", _GRID, (0, 6, 54, 59))
_OF_TABLE = _precomputed("id1", _TABLE, (0, 2))


def test_the_file_has_1_line_per_recipe_in_an_order_that_does_not_depend_on_the_input(tmp_path):
    """Reading the file returns the tuples that were written, in the same order whatever their order was, and each
    recipe of a formula is 1 line, so that a changed recipe is 1 changed line in a diff."""
    # --- arrange ----------------------
    path = tmp_path / "tuples.json"
    precomputed_param_tuples = [_OF_GRID_OF_OTHER_FORMULA, _OF_TABLE, _OF_GRID]

    # --- act --------------------------
    write_precomputed_param_tuples(path, precomputed_param_tuples)
    text = path.read_text()
    write_precomputed_param_tuples(path, reversed(precomputed_param_tuples))

    # --- assert -----------------------
    assert path.read_text() == text
    first_line, *lines, last_line = text.splitlines()
    assert (first_line, len(lines), last_line) == ("[", 3, "]")
    loaded = load_precomputed_param_tuples(path)
    assert len(loaded) == 3
    assert all(param_tuples in loaded for param_tuples in precomputed_param_tuples)


def test_precomputed_tuples_are_found_by_their_formula_and_recipe(tmp_path):
    """The tuples read from a file are found for their recipe of their formula, and not for another formula, another
    `n_tuples` or other axes."""
    # --- arrange ----------------------
    path = tmp_path / "tuples.json"
    write_precomputed_param_tuples(path, [_OF_GRID, _OF_GRID_OF_OTHER_FORMULA, _OF_TABLE])
    loaded = load_precomputed_param_tuples(path)

    def find(formula_stable_id, recipe) -> PrecomputedParamTuples | None:
        """Return the tuples found among those that were loaded."""
        return find_precomputed_param_tuples(loaded, formula_stable_id=formula_stable_id, recipe=recipe)

    # --- act / assert -----------------
    assert find("id1", _GRID) == _OF_GRID
    assert find("id2", _GRID) == _OF_GRID_OF_OTHER_FORMULA
    assert find("id1", _TABLE) == _OF_TABLE
    assert find("id2", _TABLE) is None
    assert find("id1", ParamProductGrid(axes=_GRID.axes, n_tuples=5)) is None
    assert find("id1", ParamProductGrid(axes=(_GRID.axes[1], _GRID.axes[0]), n_tuples=4)) is None
