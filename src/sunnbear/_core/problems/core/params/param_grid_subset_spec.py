"""A `ParamGridSubsetSpec` identifies the tuples of a `ParamSubsetGrid`."""

from dataclasses import dataclass

from .param_axis import ParamAxis


# ==================================================================================================
#  ParamGridSubsetSpec
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamGridSubsetSpec:
    """`ParamGridSubsetSpec` says which subset max-div has to pick: from which grid, and how many tuples.

    Recipes with the same spec have the same tuples. A `ParamSubsetGrid` also has a `summary`, which doesn't change
    its tuples and is not part of the spec.
    """

    axes: tuple[ParamAxis, ...]
    n_tuples: int
