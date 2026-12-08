"""The recipes of the CDFs with half-line support come in their 4 kinds, with the distances of each kind."""

from sunnbear._core.problems.catalog.c02_standard_function_families.c11_continuous_cumulative_distributions import (
    c02_half_line_support,
)
from sunnbear._core.problems.core import ParamAxis, ParamNotation

HalfLineRecipeKind = c02_half_line_support.helpers.HalfLineRecipeKind
HalfLineRecipeSpec = c02_half_line_support.helpers.HalfLineRecipeSpec
half_line_recipes = c02_half_line_support.helpers.half_line_recipes


def test_half_line_recipes_give_1_recipe_per_kind_with_its_distances():
    """The 4 recipes come in the order of `HalfLineRecipeKind`, and each keeps d1 and d2 within its kind's ranges."""
    # --- arrange ----------------------
    spec = HalfLineRecipeSpec(
        shape_axes=(ParamAxis("k", 0.0, 2.0, 0.5, ParamNotation.POW2),), log10_range_of_r=(-0.5, 0.5), n_tuples=180
    )

    # --- act --------------------------
    recipes = half_line_recipes(body=spec, lower_tail=spec, upper_tail=spec, step=spec)

    # --- assert -----------------------
    assert [recipe.summary.split(":")[0] for recipe in recipes] == ["Body", "Lower tail", "Upper tail", "Step"]
    for recipe, kind in zip(recipes, HalfLineRecipeKind, strict=True):
        for _, _, d1, d2 in recipe.tuples():
            assert 10.0 ** kind.log10_range_of_d1[0] <= d1 <= 10.0 ** kind.log10_range_of_d1[1] * (1.0 + 1e-12)
            assert (
                10.0 ** kind.log10_range_of_d2[0] * (1.0 - 1e-12)
                <= d2
                <= 10.0 ** kind.log10_range_of_d2[1] * (1.0 + 1e-12)
            )


def test_half_line_recipe_takes_its_own_step_of_r():
    """A spec's step of ``r`` replaces the kind's default step."""
    # --- arrange ----------------------
    spec = HalfLineRecipeSpec(
        shape_axes=(ParamAxis("k", 0.0, 2.0, 0.5, ParamNotation.POW2),),
        log10_range_of_r=(-0.1, 0.1),
        n_tuples=180,
        log10_step_of_r=0.01,
    )

    # --- act --------------------------
    step_recipe = half_line_recipes(body=spec, lower_tail=spec, upper_tail=spec, step=spec)[-1]

    # --- assert -----------------------
    r_axis = next(axis for axis in step_recipe.axes if axis.param_name == "r")
    assert len(r_axis.values()) == 21
