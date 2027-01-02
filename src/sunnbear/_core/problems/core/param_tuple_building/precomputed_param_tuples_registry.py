"""The registry of precomputed tuples finds the stored tuples of a recipe.

The registry starts without files: the package of the shipped formulas registers the file that holds the tuples of the
formulas' recipes.
"""

from pathlib import Path
from typing import ClassVar

from sunnbear._core.problems.core.params import ParamRecipe

from .precomputed_param_tuples import (
    PrecomputedParamTuples,
    find_precomputed_param_tuples,
    load_precomputed_param_tuples,
)


# ==================================================================================================
#  PrecomputedParamTuplesRegistry
# ==================================================================================================
class PrecomputedParamTuplesRegistry:
    """`PrecomputedParamTuplesRegistry` finds the precomputed tuples of a recipe, in the registered files."""

    _paths: ClassVar[tuple[Path, ...]] = ()
    _precomputed_param_tuples: ClassVar[tuple[PrecomputedParamTuples, ...] | None] = None

    @classmethod
    def register_file(cls, path: Path) -> None:
        """Let `find` search this file.

        The next search reads every registered file, also those that an earlier search read. If 2 files have tuples of
        the same recipe of the same formula, `find` returns those from the file that was registered last.
        """
        cls._paths = (path, *cls._paths)
        cls._precomputed_param_tuples = None

    @classmethod
    def find(cls, formula_stable_id: str, recipe: ParamRecipe) -> PrecomputedParamTuples | None:
        """Return the precomputed tuples of this recipe of this formula, or None if no registered file has them."""
        if cls._precomputed_param_tuples is None:
            cls._precomputed_param_tuples = tuple(
                param_tuples for path in cls._paths for param_tuples in load_precomputed_param_tuples(path)
            )
        return find_precomputed_param_tuples(
            cls._precomputed_param_tuples, formula_stable_id=formula_stable_id, recipe=recipe
        )
