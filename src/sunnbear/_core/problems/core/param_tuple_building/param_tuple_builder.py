"""`ParamTupleBuilder` selects the combinations of a recipe that become parameter tuples of a formula."""

from collections.abc import Callable
from dataclasses import dataclass

from sunnbear._core.problems.core.params import ParamRecipe, ParamTupleValidity

from .param_tuple_pool import ParamTuplePool
from .param_tuple_pool_settings import ParamTuplePoolSettings
from .param_tuple_subset_problem import ParamTupleSubsetProblem
from .param_tuple_subset_selector import ParamTupleSubsetSelector

# More max-div iterations per tuple take longer, and hardly make a subset more even. The shipped tuples are precomputed,
# so another number of iterations changes them only after `make precomputed-data RECOMPUTE_ALL=1`.
_N_ITERATIONS_PER_TUPLE = 10


# ==================================================================================================
#  ParamTupleBuilder
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamTupleBuilder:
    """`ParamTupleBuilder` selects the combinations of a recipe that become parameter tuples of a formula.

    It selects them anew at each call. For a recipe with an `n_tuples`, the library max-div picks an evenly spread
    subset of the valid combinations. The picked combinations can differ slightly between platforms, and picking them
    can take long; the docstring of `ParamRecipe` says how long.

    Attributes:
        check_validity: The formula's check of a parameter tuple, `Formula.check_param_tuple_validity`.
    """

    check_validity: Callable[..., ParamTupleValidity]

    def build_pool(self, recipe: ParamRecipe) -> ParamTuplePool:
        """Return the pool of valid combinations from which max-div picks the subset of the recipe.

        Raises:
            ValueError: If the recipe has no `n_tuples`, or if fewer valid combinations are found than its `n_tuples`.
        """
        return ParamTuplePool.from_recipe(
            recipe, check_validity=self.check_validity, settings=ParamTuplePoolSettings.for_catalog()
        )

    def select_combination_indices(self, recipe: ParamRecipe) -> tuple[int, ...]:
        """Return the indices of the combinations that the recipe keeps: all valid ones, or `n_tuples` of them.

        The indices are in ascending order.

        Raises:
            ValueError: If fewer valid combinations are found than the recipe's `n_tuples`.
        """
        if recipe.n_tuples is None:
            return tuple(
                index for index, combination in enumerate(recipe.combinations()) if self.check_validity(*combination)
            )
        else:
            selector = ParamTupleSubsetSelector(
                problem=ParamTupleSubsetProblem(pool=self.build_pool(recipe), n_tuples=recipe.n_tuples),
                n_iterations_per_tuple=_N_ITERATIONS_PER_TUPLE,
            )
            return selector.select_combination_indices()
