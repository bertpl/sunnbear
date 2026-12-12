"""A formula checks its declared parameter names at class definition."""

import pytest

from sunnbear._core.problems.core import Formula, ParamAxis, ParamProductGrid, ParamRecipe
from tests.problems.helpers.example_formulas import ExampleCubic


def _define_formula(declared_param_names: object):
    """Define and return a formula of 1 parameter, with the given `param_names`."""

    class LineThroughOrigin(Formula):
        number = (99, 990)
        name = "Line through origin"
        param_names = declared_param_names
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
