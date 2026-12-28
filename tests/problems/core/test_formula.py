"""A formula checks its parameter names at class definition, and checks the signs of ``f`` at the interval's bounds."""

import pytest

from sunnbear._core.problems.core import Formula, ParamAxis, ParamProductGrid, ParamRecipe
from tests.problems.helpers.example_formulas import ExampleCubic, ExampleOddPowerParamConditions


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
