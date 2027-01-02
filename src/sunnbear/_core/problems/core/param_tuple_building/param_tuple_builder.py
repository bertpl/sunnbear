"""`ParamTupleBuilder` turns the combinations of a recipe into the parameter tuples of a formula."""

from collections.abc import Callable
from dataclasses import dataclass

from sunnbear._core.problems.core.params import ParamProductGrid, ParamRecipe, ParamTupleValidity

from .grid_subset_selector import GridSubsetSelectionSettings, GridSubsetSelector
from .precomputed_param_tuples import PrecomputedParamTuples
from .precomputed_param_tuples_registry import PrecomputedParamTuplesRegistry


# ==================================================================================================
#  ParamTupleBuilder
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamTupleBuilder:
    """`ParamTupleBuilder` builds the valid parameter tuples of 1 formula from its recipes.

    For a recipe with an `n_tuples`, it first takes the recipe's evenly spread subset, and then drops the combinations
    that the formula rejects.

    The subsets of sunnbear's own formulas are precomputed (`PrecomputedParamTuplesRegistry`), so they are the same on
    every platform. The library max-div, which picks a subset, runs only for other subsets. Their combinations can
    differ slightly between platforms:

    - the first such subset after an installation takes about half a minute, because max-div then compiles its functions
      once;
    - after that, a subset takes from less than a second to about 20 seconds, and each process caches the subsets that
      max-div picked.

    Attributes:
        check_validity: The formula's check of a parameter tuple, `Formula.check_param_tuple_validity`.
        formula_stable_id: The formula's stable id, or None for a formula without one, which has no precomputed tuples.
    """

    check_validity: Callable[..., ParamTupleValidity]
    formula_stable_id: str | None

    def build(self, recipe: ParamRecipe) -> tuple[tuple[float, ...], ...]:
        """Return the recipe's valid tuples, in the order of its combinations.

        With an `n_tuples`, these are the valid ones among the combinations of the subset, so they can be fewer than
        `n_tuples`. If the subset is precomputed, its stored combinations are taken; otherwise, max-div picks them,
        which can take long.

        Raises:
            ValueError: If a recipe that is not a `ParamProductGrid` has an `n_tuples`.
        """
        if recipe.n_tuples is None:
            combinations = recipe.combinations()
        else:
            combinations = map(recipe.combination_at, self._find_or_pick_combination_indices(recipe))
        return tuple(combination for combination in combinations if self.check_validity(*combination))

    def precompute_tuples(
        self, recipe: ParamRecipe, *, stored: PrecomputedParamTuples | None
    ) -> PrecomputedParamTuples:
        """Return `stored` if it is still up to date, and otherwise let max-div pick the tuples.

        Args:
            recipe: The recipe to pick tuples of, which has an `n_tuples`.
            stored: The formula's stored tuples. They are up to date if they belong to this recipe. With None, max-div
                always picks the tuples.

        Raises:
            ValueError: If the formula has no stable id, or if a recipe that is not a `ParamProductGrid` has an
                `n_tuples`.
        """
        if self.formula_stable_id is None:
            raise ValueError("Only a formula with a stable id can have precomputed parameter tuples.")
        recipe_definition = recipe.definition_to_json_values()
        if stored is not None and stored.belongs_to(
            formula_stable_id=self.formula_stable_id, recipe_definition=recipe_definition
        ):
            return stored
        else:
            return PrecomputedParamTuples(
                formula_stable_id=self.formula_stable_id,
                recipe_definition=recipe_definition,
                combination_indices=self._pick_combination_indices(recipe),
            )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _find_or_pick_combination_indices(self, recipe: ParamRecipe) -> tuple[int, ...]:
        """Return the indices of the combinations in the recipe's subset: the stored ones, if the formula has them."""
        if self.formula_stable_id is None:
            precomputed_param_tuples = None
        else:
            precomputed_param_tuples = PrecomputedParamTuplesRegistry.find(self.formula_stable_id, recipe)
        if precomputed_param_tuples is not None:
            return precomputed_param_tuples.combination_indices
        else:
            return self._pick_combination_indices(recipe)

    @staticmethod
    def _pick_combination_indices(recipe: ParamRecipe) -> tuple[int, ...]:
        """Let max-div pick the recipe's subset, and return the indices of its combinations, in ascending order.

        Raises:
            ValueError: If the recipe has no `n_tuples`, or is not a `ParamProductGrid`, because the selection needs the
                axes of a grid.
        """
        if recipe.n_tuples is None or not isinstance(recipe, ParamProductGrid):
            raise ValueError(f"Only a ParamProductGrid with n_tuples can have a subset (got {recipe}).")
        varied_axis_indices = [i_axis for i_axis, axis in enumerate(recipe.axes) if len(axis.values()) > 1]
        selector = GridSubsetSelector(
            positions_per_axis=tuple(
                recipe.axes[i_axis].values_scaled_to_unit_interval() for i_axis in varied_axis_indices
            ),
            n_tuples=recipe.n_tuples,
            settings=GridSubsetSelectionSettings.for_catalog(),
        )
        combination_indices = []
        for cell in selector.select_cells():
            index_per_axis = [0] * len(recipe.axes)
            for i_axis, index in zip(varied_axis_indices, cell, strict=True):
                index_per_axis[i_axis] = index
            combination_indices.append(recipe.tuple_index(tuple(index_per_axis)))
        return tuple(sorted(combination_indices))
