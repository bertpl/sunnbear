"""`PrecomputedParamTuples` holds the precomputed tuples of all formulas, 1 `PrecomputedParamTuplesEntry` per recipe."""

from dataclasses import dataclass
from typing import Any, Self

from sunnbear._core.problems.core.params import ParamRecipe


# ==================================================================================================
#  PrecomputedParamTuplesEntry
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class PrecomputedParamTuplesEntry:
    """`PrecomputedParamTuplesEntry` holds the tuples of 1 recipe, as indices into that recipe's combinations.

    Attributes:
        formula_stable_id: The stable id of the formula that has the recipe.
        recipe_definition: The values that determine the recipe's tuples, as `ParamRecipe.definition_to_json_values`
            gives them.
        combination_indices: The picked combinations, as ascending indices for `ParamRecipe.combination_at`. They
            include those that the formula rejects, which `Formula.build_param_tuples` leaves out.
    """

    formula_stable_id: str
    recipe_definition: dict[str, Any]
    combination_indices: tuple[int, ...]

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_recipe(cls, recipe: ParamRecipe, *, formula_stable_id: str, combination_indices: tuple[int, ...]) -> Self:
        """Return the entry that `PrecomputedParamTuples.find` finds for this recipe of this formula."""
        return cls(
            formula_stable_id=formula_stable_id,
            recipe_definition=recipe.definition_to_json_values(),
            combination_indices=combination_indices,
        )


# ==================================================================================================
#  PrecomputedParamTuples
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class PrecomputedParamTuples:
    """`PrecomputedParamTuples` holds the precomputed tuples of all formulas."""

    entries: tuple[PrecomputedParamTuplesEntry, ...]

    def find(self, formula_stable_id: str | None, recipe: ParamRecipe) -> PrecomputedParamTuplesEntry | None:
        """Return the entry of this recipe of this formula, or None if there is none."""
        recipe_definition = recipe.definition_to_json_values()
        for entry in self.entries:
            if entry.formula_stable_id == formula_stable_id and entry.recipe_definition == recipe_definition:
                return entry
        return None
