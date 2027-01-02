"""`ParamTupleBuilder` selects the combinations of a recipe that a formula may turn into parameter tuples."""

from collections.abc import Callable
from dataclasses import dataclass

from sunnbear._core.problems.core.params import ParamProductGrid, ParamRecipe, ParamTupleValidity

from .grid_subset_selector import GridSubsetSelectionSettings, GridSubsetSelector


# ==================================================================================================
#  ParamTupleBuilder
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamTupleBuilder:
    """`ParamTupleBuilder` selects the combinations of a recipe that a formula may turn into parameter tuples.

    It selects them anew at each call. For a recipe with an `n_tuples`, the library max-div picks the combinations.
    The picked combinations can differ slightly between platforms, and picking them can take long:

    - the first such recipe after an installation takes about half a minute, because max-div then compiles its functions
      once;
    - after that, a recipe takes from less than a second to about 20 seconds.

    Attributes:
        check_validity: The formula's check of a parameter tuple, `Formula.check_param_tuple_validity`.
    """

    check_validity: Callable[..., ParamTupleValidity]

    def select_combination_indices(self, recipe: ParamRecipe) -> tuple[int, ...]:
        """Return the indices of the recipe's combinations to use: all valid ones, or those of its subset.

        The indices are in ascending order. The subset is picked before the formula's check, so it can include invalid
        combinations.

        Raises:
            ValueError: If a recipe that is not a `ParamProductGrid` has an `n_tuples`.
        """
        if recipe.n_tuples is None:
            return tuple(
                index for index, combination in enumerate(recipe.combinations()) if self.check_validity(*combination)
            )
        elif isinstance(recipe, ParamProductGrid):
            return self._select_subset_indices(recipe, n_tuples=recipe.n_tuples)
        else:
            raise ValueError(f"Only a ParamProductGrid can have an n_tuples (got {recipe}).")

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _select_subset_indices(recipe: ParamProductGrid, *, n_tuples: int) -> tuple[int, ...]:
        """Let max-div pick `n_tuples` combinations of the grid, and return their indices, in ascending order."""
        # an axis with 1 value takes no part in the selection, and keeps the index 0 in every combination
        varied_axis_indices = [i_axis for i_axis, axis in enumerate(recipe.axes) if len(axis.values()) > 1]
        selector = GridSubsetSelector(
            positions_per_axis=tuple(
                recipe.axes[i_axis].values_scaled_to_unit_interval() for i_axis in varied_axis_indices
            ),
            n_tuples=n_tuples,
            settings=GridSubsetSelectionSettings.for_catalog(),
        )
        combination_indices = []
        for cell in selector.select_cells():
            index_per_axis = [0] * len(recipe.axes)
            for i_axis, index in zip(varied_axis_indices, cell, strict=True):
                index_per_axis[i_axis] = index
            combination_indices.append(recipe.tuple_index(tuple(index_per_axis)))
        return tuple(sorted(combination_indices))
