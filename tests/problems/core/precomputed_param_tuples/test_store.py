"""`PrecomputedParamTuplesStore` reads the artifact once per process, and again after a `save`."""

import importlib.metadata

from sunnbear._core.artifacts import ArtifactStore
from sunnbear._core.problems.core import ParamAxis, ParamProductGrid
from sunnbear._core.problems.core.precomputed_param_tuples import (
    PrecomputedParamTuples,
    PrecomputedParamTuplesEntry,
    PrecomputedParamTuplesStore,
)

_RECIPE = ParamProductGrid(axes=(ParamAxis("a", 0.0, 9.0, 1.0),), n_tuples=2)
_TUPLES, _OTHER_TUPLES = (
    PrecomputedParamTuples(
        entries=tuple(
            PrecomputedParamTuplesEntry.from_recipe(
                _RECIPE, formula_stable_id=stable_id, pool_hash="0123abcd", combination_indices=(0, last_index)
            )
            for stable_id in ("id1", "id2")
        )
    )
    for last_index in (9, 8)
)


def test_saved_tuples_are_loaded_with_their_version_of_max_div(
    temporary_precomputed_param_tuples_store,
):
    """A save creates or replaces the artifact that `load` reads, and records the installed version of max-div."""
    # --- act / assert -----------------
    for precomputed_param_tuples in (_TUPLES, _OTHER_TUPLES):
        PrecomputedParamTuplesStore.save(precomputed_param_tuples)
        assert PrecomputedParamTuplesStore.load() == precomputed_param_tuples
    assert PrecomputedParamTuplesStore.load_max_div_version() == importlib.metadata.version("max-div")


def test_the_artifact_is_read_once(temporary_precomputed_param_tuples_store, monkeypatch):
    """A second `load` returns the same object, without reading the artifact again."""
    # --- arrange ----------------------
    PrecomputedParamTuplesStore.save(_TUPLES)
    loaded_tuples = PrecomputedParamTuplesStore.load()
    monkeypatch.setattr(ArtifactStore, "load", None)  # a call would raise

    # --- act / assert -----------------
    assert PrecomputedParamTuplesStore.load() is loaded_tuples
