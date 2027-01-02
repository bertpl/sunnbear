"""This module holds the precomputed tuples of a recipe, and reads and writes the file that stores them.

Precomputed tuples are those that the library max-div picked once, on 1 machine. The tuples that max-div picks can
differ slightly between platforms, and between versions of max-div and numba, so sunnbear ships the stored ones, which
are the same in every installation.

The file is a JSON list with 1 line per recipe, so that a changed recipe is 1 changed line in a diff. The lines are
sorted, so that their order doesn't depend on the order of the formulas and their recipes.
"""

import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Self

from sunnbear._core.problems.core.params import ParamRecipe


# ==================================================================================================
#  PrecomputedParamTuples
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class PrecomputedParamTuples:
    """`PrecomputedParamTuples` holds the tuples of 1 recipe of 1 formula, as indices into the recipe's combinations.

    Attributes:
        formula_stable_id: The stable id of the formula that has the recipe.
        recipe_definition: The recipe's axes or rows and its `n_tuples`, as `ParamRecipe.definition_to_json_values`
            gives them.
        combination_indices: The picked combinations, as ascending indices for `ParamRecipe.combination_at`. They
            include those that the formula rejects, which `ParamTupleBuilder.build` leaves out.
    """

    formula_stable_id: str
    recipe_definition: dict[str, Any]
    combination_indices: tuple[int, ...]

    def belongs_to(self, *, formula_stable_id: str, recipe_definition: dict[str, Any]) -> bool:
        """Return whether these are the tuples of this recipe of this formula."""
        return self.formula_stable_id == formula_stable_id and self.recipe_definition == recipe_definition

    def to_json_values(self) -> dict[str, Any]:
        """Return the tuples as JSON values, 1 key per attribute."""
        return {
            "formula_stable_id": self.formula_stable_id,
            "recipe": self.recipe_definition,
            "combination_indices": list(self.combination_indices),
        }

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the tuples rebuilt from the JSON values of `to_json_values`."""
        return cls(
            formula_stable_id=json_values["formula_stable_id"],
            recipe_definition=json_values["recipe"],
            combination_indices=tuple(json_values["combination_indices"]),
        )


# ==================================================================================================
#  Collections of precomputed tuples, and their file
# ==================================================================================================
def find_precomputed_param_tuples(
    precomputed_param_tuples: Iterable[PrecomputedParamTuples], *, formula_stable_id: str, recipe: ParamRecipe
) -> PrecomputedParamTuples | None:
    """Return the first of these precomputed tuples that belongs to this recipe of this formula, or None."""
    recipe_definition = recipe.definition_to_json_values()
    for param_tuples in precomputed_param_tuples:
        if param_tuples.belongs_to(formula_stable_id=formula_stable_id, recipe_definition=recipe_definition):
            return param_tuples
    return None


def load_precomputed_param_tuples(path: Path) -> list[PrecomputedParamTuples]:
    """Return the precomputed tuples in the file, 1 item per recipe."""
    return [PrecomputedParamTuples.from_json_values(json_values) for json_values in json.loads(path.read_text())]


def write_precomputed_param_tuples(path: Path, precomputed_param_tuples: Iterable[PrecomputedParamTuples]) -> None:
    """Write the file, which then holds only these precomputed tuples."""
    lines = sorted(json.dumps(param_tuples.to_json_values()) for param_tuples in precomputed_param_tuples)
    path.write_text("[\n" + ",\n".join(lines) + "\n]\n")
