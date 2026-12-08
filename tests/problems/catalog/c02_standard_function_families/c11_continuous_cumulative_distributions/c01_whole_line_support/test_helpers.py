"""The recipes of the CDFs with whole-line support cover both sides of the origin, and share no tuple."""

import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c11_continuous_cumulative_distributions import (
    c01_whole_line_support,
)
from sunnbear._core.problems.core import ParamAxis, ParamNotation

WholeLineRecipeTupleCounts = c01_whole_line_support.helpers.WholeLineRecipeTupleCounts
whole_line_recipes = c01_whole_line_support.helpers.whole_line_recipes
_TUPLE_COUNTS = WholeLineRecipeTupleCounts(near_linear=150, body=150, tail=150, step=150)


@pytest.mark.parametrize(
    "tuple_counts_right, expected_signs_of_r",
    [
        (None, [-1] * 4),
        (_TUPLE_COUNTS, [-1] * 4 + [1] * 4),
    ],
)
def test_whole_line_recipes_put_the_root_on_each_side_that_has_tuple_counts(tuple_counts_right, expected_signs_of_r):
    """A symmetric distribution's 4 recipes put the root left of the origin; a skewed one adds 4 right of it."""
    # --- act --------------------------
    recipes = whole_line_recipes(tuple_counts_left=_TUPLE_COUNTS, tuple_counts_right=tuple_counts_right)

    # --- assert -----------------------
    signs_of_r = [{1 if t[0] > 0.0 else -1 for t in recipe.tuples()} for recipe in recipes]
    assert signs_of_r == [{sign} for sign in expected_signs_of_r]


def test_whole_line_recipes_share_no_tuple():
    """No tuple appears in 2 recipes, also with a shape axis that every recipe sweeps."""
    # --- arrange ----------------------
    shape_axes = (ParamAxis("alpha", -1.0, 1.0, 0.5, ParamNotation.POW10),)

    # --- act --------------------------
    recipes = whole_line_recipes(
        shape_axes=shape_axes, tuple_counts_left=_TUPLE_COUNTS, tuple_counts_right=_TUPLE_COUNTS
    )

    # --- assert -----------------------
    tuples = [t for recipe in recipes for t in recipe.tuples()]
    assert len(set(tuples)) == len(tuples)
