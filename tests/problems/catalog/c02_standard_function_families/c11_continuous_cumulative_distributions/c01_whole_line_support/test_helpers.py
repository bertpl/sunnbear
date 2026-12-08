"""The recipes of the CDFs with whole-line support cover both sides of the origin, and share no tuple."""

import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c11_continuous_cumulative_distributions import (
    c01_whole_line_support,
)
from sunnbear._core.problems.core import ParamAxis, ParamNotation

WholeLineRecipeSizes = c01_whole_line_support.helpers.WholeLineRecipeSizes
whole_line_recipes = c01_whole_line_support.helpers.whole_line_recipes
_SIZES = WholeLineRecipeSizes(near_linear=150, body=150, tail=150, step=150)


@pytest.mark.parametrize(
    "sizes_right, expected_signs_of_r",
    [
        (None, [-1] * 4),
        (_SIZES, [-1] * 4 + [1] * 4),
    ],
)
def test_whole_line_recipes_put_the_root_on_each_side_that_has_sizes(sizes_right, expected_signs_of_r):
    """A symmetric distribution's 4 recipes put the root left of the origin; a skewed one adds 4 right of it."""
    # --- act --------------------------
    recipes = whole_line_recipes(sizes_left=_SIZES, sizes_right=sizes_right)

    # --- assert -----------------------
    signs_of_r = [{1 if t[0] > 0.0 else -1 for t in recipe.tuples()} for recipe in recipes]
    assert signs_of_r == [{sign} for sign in expected_signs_of_r]


def test_whole_line_recipes_share_no_tuple():
    """No tuple appears in 2 recipes, also with a shape axis that every recipe sweeps."""
    # --- arrange ----------------------
    shape_axes = (ParamAxis("alpha", -1.0, 1.0, 0.5, ParamNotation.POW10),)

    # --- act --------------------------
    recipes = whole_line_recipes(shape_axes=shape_axes, sizes_left=_SIZES, sizes_right=_SIZES)

    # --- assert -----------------------
    tuples = [t for recipe in recipes for t in recipe.tuples()]
    assert len(set(tuples)) == len(tuples)
