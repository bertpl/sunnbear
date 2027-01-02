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

    _loaded_tuples: ClassVar[PrecomputedParamTuples | None] = None

    @classmethod
    def load(cls) -> PrecomputedParamTuples:
        """Return the stored tuples, which are read from the file once per process, and again after a `save`.

        Raises:
            ArtifactError: If the artifact is missing, or its manifest is malformed.
        """
        if cls._loaded_tuples is None:
            cls._loaded_tuples = ArtifactStore.load(PrecomputedParamTuplesDeclaration)
        return cls._loaded_tuples

    @classmethod
    def load_max_div_version(cls) -> str:
        """Return the version of max-div that was installed when the stored tuples were saved.

        Raises:
            ArtifactError: If the artifact is missing, or its manifest is malformed.
        """
        return ArtifactStore.load_manifest(PrecomputedParamTuplesDeclaration).built_with["max-div"]

    @classmethod
    def save(cls, precomputed_param_tuples: PrecomputedParamTuples) -> None:
        """Save the tuples if they differ from the stored ones, and let the next `load` read the file again.

        The order of the entries makes no difference. Saving other tuples records the installed version of max-div in
        the artifact's manifest. Equal tuples leave the recorded version as it is, also if another version picked them.
        """
        try:
            stored_files = PrecomputedParamTuplesDeclaration.to_files(cls.load())
        except ArtifactError:
            stored_files = None  # the artifact is missing, or its manifest is malformed
        if PrecomputedParamTuplesDeclaration.to_files(precomputed_param_tuples) != stored_files:
            ArtifactStore.save(
                PrecomputedParamTuplesDeclaration,
                precomputed_param_tuples,
                built_with={"max-div": importlib.metadata.version("max-div")},
            )
            cls._loaded_tuples = None
