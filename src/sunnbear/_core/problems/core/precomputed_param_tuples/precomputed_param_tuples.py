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
        pool_hash: The hash of the pool from which the combinations were picked (`ParamTuplePool.compute_hash`). If the
            recipe's pool now has another hash, the entry is stale.
        combination_indices: The picked combinations, as ascending indices for `ParamRecipe.combination_at`.
    """

    formula_stable_id: str
    recipe_definition: dict[str, Any]
    pool_hash: str
    combination_indices: tuple[int, ...]

    def to_json_values(self) -> dict[str, Any]:
        """Return the entry as JSON values, 1 key per attribute."""
        return {
            "formula_stable_id": self.formula_stable_id,
            "recipe": self.recipe_definition,
            "pool_hash": self.pool_hash,
            "combination_indices": list(self.combination_indices),
        }

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_recipe(
        cls, recipe: ParamRecipe, *, formula_stable_id: str, pool_hash: str, combination_indices: tuple[int, ...]
    ) -> Self:
        """Return a new entry, which `PrecomputedParamTuples.find` finds by the stable id and the recipe."""
        return cls(
            formula_stable_id=formula_stable_id,
            recipe_definition=recipe.definition_to_json_values(),
            pool_hash=pool_hash,
            combination_indices=combination_indices,
        )

    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the entry rebuilt from the JSON values of `to_json_values`."""
        return cls(
            formula_stable_id=json_values["formula_stable_id"],
            recipe_definition=json_values["recipe"],
            pool_hash=json_values["pool_hash"],
            combination_indices=tuple(json_values["combination_indices"]),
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
