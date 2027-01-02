"""`PrecomputedParamTuplesStore` is the only code that loads and saves the precomputed parameter tuples."""

import importlib.metadata
from typing import ClassVar

from sunnbear._core.artifacts import ArtifactError, ArtifactStore

from .declaration import PrecomputedParamTuplesDeclaration
from .precomputed_param_tuples import PrecomputedParamTuples


# ==================================================================================================
#  PrecomputedParamTuplesStore
# ==================================================================================================
class PrecomputedParamTuplesStore:
    """`PrecomputedParamTuplesStore` loads and saves the artifact, and keeps the loaded tuples in memory."""

    _loaded: ClassVar[PrecomputedParamTuples | None] = None

    @classmethod
    def load(cls) -> PrecomputedParamTuples:
        """Return the stored tuples, which are read from the file once per process, and again after a `save`.

        Raises:
            ArtifactError: If the artifact is missing, or its manifest is malformed.
        """
        if cls._loaded is None:
            cls._loaded = ArtifactStore.load(PrecomputedParamTuplesDeclaration)
        return cls._loaded

    @classmethod
    def save(cls, precomputed_param_tuples: PrecomputedParamTuples) -> None:
        """Save the tuples if they differ from the stored ones, and let the next `load` read the file again.

        The order of the entries makes no difference. The artifact's manifest records the installed version of max-div.
        """
        try:
            stored_files = PrecomputedParamTuplesDeclaration.to_files(cls.load())
        except ArtifactError:
            stored_files = None  # nothing is stored yet
        if PrecomputedParamTuplesDeclaration.to_files(precomputed_param_tuples) != stored_files:
            ArtifactStore.save(
                PrecomputedParamTuplesDeclaration,
                precomputed_param_tuples,
                built_with={"max-div": importlib.metadata.version("max-div")},
            )
            cls._loaded = None
