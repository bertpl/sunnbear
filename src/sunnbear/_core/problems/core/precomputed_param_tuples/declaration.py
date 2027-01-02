"""The precomputed parameter tuples are the data artifact `precomputed_param_tuples`.

The artifact is 1 JSON file: a list with 1 line per entry, so that a changed recipe is 1 changed line in a diff. The
lines are sorted, so that their order doesn't depend on the order of the formulas and their recipes.
"""

import json
from collections.abc import Mapping

from sunnbear._core.artifacts import ArtifactDeclaration

from .precomputed_param_tuples import PrecomputedParamTuples, PrecomputedParamTuplesEntry

_JSON_FILE_NAME = "precomputed_param_tuples.json"


# ==================================================================================================
#  PrecomputedParamTuplesDeclaration
# ==================================================================================================
class PrecomputedParamTuplesDeclaration(ArtifactDeclaration[PrecomputedParamTuples]):
    """`PrecomputedParamTuplesDeclaration` declares the `precomputed_param_tuples` artifact, which is 1 JSON file."""

    name = "precomputed_param_tuples"

    @classmethod
    def to_files(cls, value: PrecomputedParamTuples) -> dict[str, bytes]:
        """Return the JSON file, whose bytes don't depend on the order of the entries."""
        lines = sorted(json.dumps(entry.to_json_values()) for entry in value.entries)
        return {_JSON_FILE_NAME: ("[\n" + ",\n".join(lines) + "\n]\n").encode()}

    @classmethod
    def from_files(cls, files: Mapping[str, bytes]) -> PrecomputedParamTuples:
        """Rebuild the precomputed tuples from the JSON file."""
        entries = map(PrecomputedParamTuplesEntry.from_json_values, json.loads(files[_JSON_FILE_NAME]))
        return PrecomputedParamTuples(entries=tuple(entries))
