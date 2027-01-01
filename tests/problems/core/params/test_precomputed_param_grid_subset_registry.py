"""The registry finds a precomputed subset by its spec, and reads the registered files at the first search."""

import pytest

from sunnbear._core.problems.core import ParamAxis
from sunnbear._core.problems.core.params import (
    ParamGridSubsetSpec,
    PrecomputedParamGridSubset,
    PrecomputedParamGridSubsetRegistry,
    write_precomputed_param_grid_subsets,
)

_AXES = (ParamAxis("a", 0.0, 9.0, 1.0),)


@pytest.fixture
def empty_registry(monkeypatch):
    """Give the test a registry without files."""
    monkeypatch.setattr(PrecomputedParamGridSubsetRegistry, "_paths", ())
    monkeypatch.setattr(PrecomputedParamGridSubsetRegistry, "_subsets_by_spec", None)


def test_the_registry_finds_the_subsets_of_every_registered_file(empty_registry, tmp_path):
    """A subset is found by its spec, also in a file that is registered after the first search, and None is returned
    for a spec that no file has."""
    # --- arrange ----------------------
    subsets = [
        PrecomputedParamGridSubset(axes=_AXES, tuple_indices=(0, 9)),
        PrecomputedParamGridSubset(axes=_AXES, tuple_indices=(0, 4, 9)),
    ]

    # --- act / assert -----------------
    for i, subset in enumerate(subsets):
        assert PrecomputedParamGridSubsetRegistry.find(subset.subset_spec) is None
        path = tmp_path / f"subsets_{i}.json"
        write_precomputed_param_grid_subsets(path, [subset])
        PrecomputedParamGridSubsetRegistry.register_file(path)
    assert [PrecomputedParamGridSubsetRegistry.find(subset.subset_spec) for subset in subsets] == subsets
    assert PrecomputedParamGridSubsetRegistry.find(ParamGridSubsetSpec(axes=_AXES, n_tuples=4)) is None


def test_a_file_is_read_at_the_first_search_only(empty_registry, tmp_path):
    """Registering a file doesn't read it, and a second search doesn't read it again."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    subset = PrecomputedParamGridSubset(axes=_AXES, tuple_indices=(0, 9))

    # --- act --------------------------
    PrecomputedParamGridSubsetRegistry.register_file(path)  # the file doesn't exist yet
    write_precomputed_param_grid_subsets(path, [subset])
    PrecomputedParamGridSubsetRegistry.find(subset.subset_spec)
    path.unlink()

    # --- assert -----------------------
    assert PrecomputedParamGridSubsetRegistry.find(subset.subset_spec) == subset
