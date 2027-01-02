"""The tests of this package share these checks of a parameter tuple, and builders of a grid and a pool."""

from sunnbear._core.problems.core import (
    ParamAxis,
    ParamConditionsEnum,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.core.param_tuple_building import ParamTupleBuilder, ParamTuplePool


class ExampleConditions(ParamConditionsEnum):
    """`ExampleConditions` holds the condition of `accept_a_below_5`."""

    A_IS_BELOW_5 = r"$\param{a} < 5$"


def accept_all(*params: float) -> ParamTupleValidity:
    """Accept every parameter tuple."""
    return ParamTupleValidity.new_valid()


def accept_a_below_5(a: float, *other_params: float) -> ParamTupleValidity:
    """Accept a parameter tuple whose first value is below 5."""
    if a < 5.0:
        return ParamTupleValidity.new_valid()
    else:
        return ParamTupleValidity.new_invalid(ExampleConditions.A_IS_BELOW_5)


def build_grid(*axis_lengths: int, n_tuples: int) -> ParamProductGrid:
    """Return a grid of 1 to 4 axes of these lengths, named `a` to `d`, whose values are the integers from 0 on."""
    axes = tuple(
        ParamAxis(name, 0.0, n_values - 1.0, 1.0) for name, n_values in zip("abcd", axis_lengths, strict=False)
    )
    return ParamProductGrid(axes=axes, n_tuples=n_tuples)


def build_pool(recipe: ParamRecipe, check_validity=accept_all) -> ParamTuplePool:
    """Return the recipe's pool, built by a `ParamTupleBuilder` with this `check_validity`."""
    return ParamTupleBuilder(check_validity=check_validity).build_pool(recipe)
