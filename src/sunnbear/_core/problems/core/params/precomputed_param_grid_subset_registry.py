"""The registry of precomputed subsets finds the precomputed tuples of a `ParamSubsetGrid`.

The registry starts without files: the package of the shipped formulas registers the file that holds the tuples of the
formulas' recipes.
"""

from pathlib import Path
from typing import ClassVar

from .param_grid_subset_spec import ParamGridSubsetSpec
from .precomputed_param_grid_subsets import PrecomputedParamGridSubset, load_precomputed_param_grid_subsets


# ==================================================================================================
#  PrecomputedParamGridSubsetRegistry
# ==================================================================================================
class PrecomputedParamGridSubsetRegistry:
    """`PrecomputedParamGridSubsetRegistry` finds a precomputed subset by its spec, in the registered files."""

    _paths: ClassVar[tuple[Path, ...]] = ()
    _subsets_by_spec: ClassVar[dict[ParamGridSubsetSpec, PrecomputedParamGridSubset] | None] = None

    @classmethod
    def register_file(cls, path: Path) -> None:
        """Let `find` search this file.

        The next search reads every registered file, also those that an earlier search read. If 2 files have a subset
        with the same spec, `find` returns the one from the file that was registered last.
        """
        cls._paths = (*cls._paths, path)
        cls._subsets_by_spec = None

    @classmethod
    def find(cls, spec: ParamGridSubsetSpec) -> PrecomputedParamGridSubset | None:
        """Return the precomputed subset with this spec, or None if no registered file has it."""
        if cls._subsets_by_spec is None:
            subsets = (subset for path in cls._paths for subset in load_precomputed_param_grid_subsets(path))
            cls._subsets_by_spec = {subset.subset_spec: subset for subset in subsets}
        return cls._subsets_by_spec.get(spec)
