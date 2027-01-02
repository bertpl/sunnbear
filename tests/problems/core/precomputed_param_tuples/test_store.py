"""`PrecomputedParamTuplesStore` reads the artifact once per process, and writes it only if the tuples changed."""

import importlib.metadata

from sunnbear._core.artifacts import ArtifactStore
from sunnbear._core.problems.core import ParamAxis, ParamProductGrid
from sunnbear._core.problems.core.precomputed_param_tuples import (
    PrecomputedParamTuples,
    PrecomputedParamTuplesDeclaration,
    PrecomputedParamTuplesEntry,
    PrecomputedParamTuplesStore,
)

_RECIPE_DEFINITION = ParamProductGrid(axes=(ParamAxis("a", 0.0, 9.0, 1.0),), n_tuples=2).definition_to_json_values()
_TUPLES, _OTHER_TUPLES = (
    PrecomputedParamTuples(
        entries=tuple(
            PrecomputedParamTuplesEntry(
                formula_stable_id=stable_id, recipe_definition=_RECIPE_DEFINITION, combination_indices=(0, last_index)
            )
            for stable_id in ("id1", "id2")
        )
    )
    for last_index in (9, 8)
)


def test_saved_tuples_are_loaded_and_the_manifest_records_the_version_of_max_div(empty_precomputed_param_tuples_store):
    """The first save creates the artifact, and a later one with other tuples replaces them for the next `load`."""
    # --- act / assert -----------------
    for precomputed_param_tuples in (_TUPLES, _OTHER_TUPLES):
        PrecomputedParamTuplesStore.save(precomputed_param_tuples)
        assert PrecomputedParamTuplesStore.load() == precomputed_param_tuples
    manifest = ArtifactStore.load_manifest(PrecomputedParamTuplesDeclaration)
    assert manifest.built_with["max-div"] == importlib.metadata.version("max-div")


def test_unchanged_tuples_are_not_saved_again(empty_precomputed_param_tuples_store, monkeypatch):
    """Saving the stored tuples writes nothing, also if their entries are in another order."""
    # --- arrange ----------------------
    PrecomputedParamTuplesStore.save(_TUPLES)
    monkeypatch.setattr(ArtifactStore, "save", None)  # a call would raise

    # --- act / assert -----------------
    PrecomputedParamTuplesStore.save(_TUPLES)
    PrecomputedParamTuplesStore.save(PrecomputedParamTuples(entries=_TUPLES.entries[::-1]))


def test_the_artifact_is_read_once(empty_precomputed_param_tuples_store, monkeypatch):
    """A second `load` returns the same object, without reading the artifact again."""
    # --- arrange ----------------------
    PrecomputedParamTuplesStore.save(_TUPLES)
    loaded_tuples = PrecomputedParamTuplesStore.load()
    monkeypatch.setattr(ArtifactStore, "load", None)  # a call would raise

    # --- act / assert -----------------
    assert PrecomputedParamTuplesStore.load() is loaded_tuples
