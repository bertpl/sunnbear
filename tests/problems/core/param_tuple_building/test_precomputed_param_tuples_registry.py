"""The registry finds the precomputed tuples of a recipe, and reads the registered files at the first search."""

import pytest

from sunnbear._core.problems.core import ParamAxis, ParamProductGrid
from sunnbear._core.problems.core.param_tuple_building import (
    PrecomputedParamTuples,
    PrecomputedParamTuplesRegistry,
    write_precomputed_param_tuples,
)

_RECIPE = ParamProductGrid(axes=(ParamAxis("a", 0.0, 9.0, 1.0),), n_tuples=2)


@pytest.fixture
def empty_registry(monkeypatch):
    """Give the test a registry without files."""
    monkeypatch.setattr(PrecomputedParamTuplesRegistry, "_paths", ())
    monkeypatch.setattr(PrecomputedParamTuplesRegistry, "_precomputed_param_tuples", None)


def _write_file(path, formula_stable_id, combination_indices) -> PrecomputedParamTuples:
    """Write and return precomputed tuples of `_RECIPE`."""
    param_tuples = PrecomputedParamTuples(
        formula_stable_id=formula_stable_id,
        recipe_definition=_RECIPE.definition_to_json_values(),
        combination_indices=combination_indices,
    )
    write_precomputed_param_tuples(path, [param_tuples])
    return param_tuples


def test_the_registry_finds_the_tuples_of_every_registered_file(empty_registry, tmp_path):
    """A file that is registered after the first search is searched too, and None is returned for a formula
    whose tuples are in no file."""
    # --- arrange ----------------------
    path_of_id1, path_of_id2 = tmp_path / "id1.json", tmp_path / "id2.json"
    tuples_of_id1 = _write_file(path_of_id1, "id1", (0, 9))
    tuples_of_id2 = _write_file(path_of_id2, "id2", (0, 8))

    # --- act / assert -----------------
    PrecomputedParamTuplesRegistry.register_file(path_of_id1)
    assert PrecomputedParamTuplesRegistry.find("id1", _RECIPE) == tuples_of_id1
    assert PrecomputedParamTuplesRegistry.find("id2", _RECIPE) is None
    PrecomputedParamTuplesRegistry.register_file(path_of_id2)
    assert PrecomputedParamTuplesRegistry.find("id1", _RECIPE) == tuples_of_id1
    assert PrecomputedParamTuplesRegistry.find("id2", _RECIPE) == tuples_of_id2


def test_the_file_that_was_registered_last_comes_first(empty_registry, tmp_path):
    """Where 2 files have tuples of the same recipe of the same formula, those of the last registered file are found."""
    # --- arrange ----------------------
    first_path, last_path = tmp_path / "first.json", tmp_path / "last.json"
    _write_file(first_path, "id1", (0, 9))
    tuples_of_last_file = _write_file(last_path, "id1", (0, 8))

    # --- act --------------------------
    PrecomputedParamTuplesRegistry.register_file(first_path)
    PrecomputedParamTuplesRegistry.register_file(last_path)

    # --- assert -----------------------
    assert PrecomputedParamTuplesRegistry.find("id1", _RECIPE) == tuples_of_last_file


def test_a_file_is_read_at_the_first_search_only(empty_registry, tmp_path):
    """Registering a file doesn't read it, and a second search doesn't read it again."""
    # --- arrange ----------------------
    path = tmp_path / "id1.json"

    # --- act --------------------------
    PrecomputedParamTuplesRegistry.register_file(path)  # the file doesn't exist yet
    param_tuples = _write_file(path, "id1", (0, 9))
    PrecomputedParamTuplesRegistry.find("id1", _RECIPE)
    path.unlink()

    # --- assert -----------------------
    assert PrecomputedParamTuplesRegistry.find("id1", _RECIPE) == param_tuples
