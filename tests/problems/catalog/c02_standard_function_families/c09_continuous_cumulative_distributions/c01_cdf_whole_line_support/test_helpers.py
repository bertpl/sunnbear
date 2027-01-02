"""The recipes of the CDFs with whole-line support cover both sides of the origin, and share no tuple."""

import itertools

import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c09_continuous_cumulative_distributions import (
    c01_cdf_whole_line_support,
)
from sunnbear._core.problems.core import ParamAxis, ParamNotation

WholeLineRecipeTupleCounts = c01_cdf_whole_line_support.helpers.WholeLineRecipeTupleCounts
WholeLineSideSpec = c01_cdf_whole_line_support.helpers.WholeLineSideSpec
whole_line_recipes = c01_cdf_whole_line_support.helpers.whole_line_recipes
_SIDE_SPEC = WholeLineSideSpec(tuple_counts=WholeLineRecipeTupleCounts(near_linear=150, body=150, tail=150, step=150))
_SHAPE_AXES = (ParamAxis("alpha", -1.0, 1.0, 0.5, ParamNotation.POW10),)
_NARROWER_SHAPE_AXES = (ParamAxis("alpha", -1.0, 0.0, 0.5, ParamNotation.POW10),)


@pytest.mark.parametrize(
    "right, expected_signs_of_r",
    [
        (None, [-1] * 4),
        (_SIDE_SPEC, [-1] * 4 + [1] * 4),
    ],
)
def test_whole_line_recipes_put_the_root_on_each_side_that_has_settings(right, expected_signs_of_r):
    """A symmetric distribution's 4 recipes put the root left of the origin; a skewed one adds 4 right of it."""
    # --- act --------------------------
    recipes = whole_line_recipes(left=_SIDE_SPEC, right=right)

    # --- assert -----------------------
    signs_of_r = [{1 if r > 0.0 else -1 for r in recipe.axes[0].values()} for recipe in recipes]
    assert signs_of_r == [{sign} for sign in expected_signs_of_r]


@pytest.mark.parametrize("shape_axes_next_to_origin", [None, _NARROWER_SHAPE_AXES])
def test_whole_line_recipes_share_no_tuple(shape_axes_next_to_origin):
    """No tuple appears in 2 recipes, also with a shape axis that every recipe sweeps, and with a narrower shape axis
    for the near-linear and body recipes."""
    # --- act --------------------------
    recipes = whole_line_recipes(
        shape_axes=_SHAPE_AXES,
        shape_axes_next_to_origin=shape_axes_next_to_origin,
        left=_SIDE_SPEC,
        right=_SIDE_SPEC,
    )

    # --- assert -----------------------
    # a pair of grids shares no combination if they have no value in common for 1 of the parameters
    for recipe, other_recipe in itertools.combinations(recipes, 2):
        pairs_of_axes = zip(recipe.axes, other_recipe.axes, strict=True)
        assert any(set(axis.values()).isdisjoint(other_axis.values()) for axis, other_axis in pairs_of_axes)


def test_whole_line_recipes_sweep_the_narrower_shape_axes_next_to_the_origin_only():
    """The near-linear and body recipes sweep `shape_axes_next_to_origin`; the tail and step recipes `shape_axes`."""
    # --- act --------------------------
    recipes = whole_line_recipes(
        shape_axes=_SHAPE_AXES, shape_axes_next_to_origin=_NARROWER_SHAPE_AXES, left=_SIDE_SPEC
    )

    # --- assert -----------------------
    shape_values = [set(recipe.axes[0].values()) for recipe in recipes]
    narrower_values, all_values = set(_NARROWER_SHAPE_AXES[0].values()), set(_SHAPE_AXES[0].values())
    assert shape_values == [narrower_values, narrower_values, all_values, all_values]
