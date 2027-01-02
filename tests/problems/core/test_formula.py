"""A formula checks its parameter names at class definition, and checks the signs and the size of ``f`` at the
interval's bounds."""

import math

import pytest

from sunnbear._core.problems.core import Formula, ParamAxis, ParamProductGrid, ParamRecipe
from sunnbear._core.problems.core.param_tuple_building import ParamTupleBuilder
from sunnbear._core.problems.core.precomputed_param_tuples import (
    PrecomputedParamTuples,
    PrecomputedParamTuplesEntry,
    PrecomputedParamTuplesStore,
)
from tests.problems.helpers.example_formulas import ExampleCubic, ExampleOddPower, ExampleOddPowerParamConditions


def _define_formula(declared_param_names: object = ("p1",), declared_param_conditions: object = ()):
    """Define and return a formula of 1 parameter, with the given `param_names` and `param_conditions`."""

    class LineThroughOrigin(Formula):
        number = (99, 990)
        name = "Line through origin"
        param_names = declared_param_names
        param_conditions = declared_param_conditions
        jit = False

        @staticmethod
        def parametrized_fun(x: float, c: float, p1: float) -> float:
            """Return the line ``p1*x - c``."""
            return p1 * x - c

        def interval_bounds(self, p1: float) -> tuple[float, float]:
            """Return the interval ``[-1, 1]``."""
            return (-1.0, 1.0)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return 1 grid over ``p1``."""
            return (ParamProductGrid(axes=(ParamAxis("p1", 0.0, 1.0, 0.5),)),)

    return LineThroughOrigin


def test_param_names_are_the_declared_names():
    """A formula's `param_names` are the names that its class declares, in order."""
    # --- act / assert -----------------
    assert ExampleCubic().param_names == ("p1",)


@pytest.mark.usefixtures("isolated_formula_registry")
@pytest.mark.parametrize(
    "declared_param_names, error, match",
    [
        ("p1", TypeError, "must be a tuple of names"),  # the parentheses around 1 name lack the comma
        (("",), ValueError, "Python identifier"),
        (("1x",), ValueError, "Python identifier"),
        (("a-b",), ValueError, "Python identifier"),
        (("a b",), ValueError, "Python identifier"),
    ],
)
def test_invalid_param_names_are_rejected(declared_param_names, error, match):
    """`param_names` that is not a tuple, or that holds a name that is no Python identifier, is rejected."""
    # --- act / assert -----------------
    with pytest.raises(error, match=match):
        _define_formula(declared_param_names)


@pytest.mark.usefixtures("isolated_formula_registry")
@pytest.mark.parametrize(
    "declared_param_conditions",
    [
        ExampleOddPowerParamConditions,  # the parentheses around 1 enum lack the comma
        (ExampleOddPowerParamConditions.P1_IS_ODD_INTEGER,),  # the tuple holds a member, not its enum
        (r"$\param{p1} > 0$",),
    ],
)
def test_invalid_param_conditions_are_rejected(declared_param_conditions):
    """`param_conditions` that is not a tuple of subclasses of `ParamConditionsEnum` is rejected."""
    # --- act / assert -----------------
    with pytest.raises(TypeError, match="must be a tuple of subclasses of ParamConditionsEnum"):
        _define_formula(declared_param_conditions=declared_param_conditions)


@pytest.mark.parametrize(
    "p1, bounds, expected",
    [
        (0.0, (-2.0, 2.0), True),  # x^3 rises through 0
        (1.0, (-0.5, 0.5), True),  # x^3 - x falls through 0
        (0.0, (1.0, 2.0), False),  # positive at both bounds
        (0.0, (-2.0, -1.0), False),  # negative at both bounds
        (0.0, (0.0, 2.0), False),  # 0 at the lower bound
        (0.0, (-2.0, 0.0), False),  # 0 at the upper bound
        (0.0, (-1e-60, 1e-60), True),  # the product of -1e-180 and 1e-180 underflows to 0
    ],
)
def test_has_opposite_signs_at_bounds(monkeypatch, p1, bounds, expected):
    """`_has_opposite_signs_at_bounds` holds only where ``f`` is negative at one bound and positive at the other."""
    # --- arrange ----------------------
    monkeypatch.setattr(ExampleCubic, "interval_bounds", lambda self, p1: bounds)

    # --- act / assert -----------------
    assert ExampleCubic()._has_opposite_signs_at_bounds(p1) is expected


@pytest.mark.parametrize(
    "bounds, expected",
    [
        ((-2.0, 2.0), True),
        ((-1e-49, 1e49), True),  # x^3 is -1e-147 and 1e147
        ((-1e-51, 0.0), True),  # a value close to 0 or equal to 0 is within the limit
        ((-1e51, 2.0), False),  # too large at the lower bound
        ((-2.0, 1e51), False),  # too large at the upper bound
        ((-2.0, math.nan), False),
    ],
)
def test_has_values_within_limit_at_bounds(monkeypatch, bounds, expected):
    """`_has_values_within_limit_at_bounds` holds only where ``abs(f)`` is at most the limit at both bounds."""
    # --- arrange ----------------------
    monkeypatch.setattr(ExampleCubic, "interval_bounds", lambda self, p1: bounds)

    # --- act / assert -----------------
    assert ExampleCubic()._has_values_within_limit_at_bounds(0.0) is expected


def test_values_at_bounds_are_not_within_limit_where_f_overflows(monkeypatch):
    """`_has_values_within_limit_at_bounds` is False where ``f`` raises `OverflowError` at a bound."""
    # --- arrange ----------------------
    monkeypatch.setattr(ExampleCubic, "interval_bounds", lambda self, p1: (1.0, 1000.0))
    monkeypatch.setattr(ExampleCubic, "parametrized_fun", staticmethod(lambda x, c, p1: math.exp(x)))

    # --- act / assert -----------------
    assert ExampleCubic()._has_values_within_limit_at_bounds(0.0) is False


# ==================================================================================================
#  Parameter tuples
# ==================================================================================================
_RECIPE_WITH_SUBSET = ParamProductGrid(axes=(ParamAxis("p1", 1.0, 9.0, 1.0),), n_tuples=3)


@pytest.fixture
def recipes_passed_to_builder(monkeypatch):
    """Let each `ParamTupleBuilder` select the indices 0, 1 and 2, and return the list of the recipes that it gets."""
    recipes = []

    def select_first_combinations(_self: ParamTupleBuilder, recipe: ParamRecipe) -> tuple[int, ...]:
        """Return the indices 0, 1 and 2, and add the recipe to the list."""
        recipes.append(recipe)
        return (0, 1, 2)

    monkeypatch.setattr(ParamTupleBuilder, "select_combination_indices", select_first_combinations)
    return recipes


def test_build_param_tuples_takes_the_precomputed_tuples(monkeypatch, recipes_passed_to_builder):
    """Where a recipe has precomputed tuples, the valid ones are returned, and nothing is computed."""
    # --- arrange ----------------------
    entry = PrecomputedParamTuplesEntry.from_recipe(
        _RECIPE_WITH_SUBSET, formula_stable_id="oddpower", pool_hash="", combination_indices=(4, 5, 8)
    )
    monkeypatch.setattr(ExampleOddPower, "stable_id", "oddpower")
    monkeypatch.setattr(PrecomputedParamTuplesStore, "_loaded_tuples", PrecomputedParamTuples(entries=(entry,)))

    # --- act --------------------------
    param_tuples = ExampleOddPower().build_param_tuples(_RECIPE_WITH_SUBSET)

    # --- assert -----------------------
    assert param_tuples == ((5.0,), (9.0,))  # the even power 6 is not valid
    assert recipes_passed_to_builder == []


@pytest.mark.parametrize("stable_id", [None, "oddpower"])
def test_build_param_tuples_computes_other_tuples_once(monkeypatch, recipes_passed_to_builder, stable_id):
    """Where no tuples are precomputed, the builder runs at the first call only, and the valid tuples are returned."""
    # --- arrange ----------------------
    monkeypatch.setattr(ExampleOddPower, "stable_id", stable_id)
    monkeypatch.setattr(PrecomputedParamTuplesStore, "_loaded_tuples", PrecomputedParamTuples(entries=()))
    formula = ExampleOddPower()

    # --- act / assert -----------------
    for _ in range(2):
        assert formula.build_param_tuples(_RECIPE_WITH_SUBSET) == ((1.0,), (3.0,))
    assert recipes_passed_to_builder == [_RECIPE_WITH_SUBSET]


@pytest.mark.parametrize(
    "stable_id, recipe", [(None, _RECIPE_WITH_SUBSET), ("oddpower", ParamProductGrid(axes=_RECIPE_WITH_SUBSET.axes))]
)
def test_the_precomputed_tuples_are_loaded_only_where_they_can_exist(
    monkeypatch, recipes_passed_to_builder, stable_id, recipe
):
    """A formula without a stable id, or a recipe without an `n_tuples`, doesn't load the precomputed tuples."""
    # --- arrange ----------------------
    monkeypatch.setattr(ExampleOddPower, "stable_id", stable_id)
    monkeypatch.setattr(PrecomputedParamTuplesStore, "load", lambda: pytest.fail("the tuples were loaded"))

    # --- act / assert -----------------
    assert ExampleOddPower().build_param_tuples(recipe) == ((1.0,), (3.0,))
