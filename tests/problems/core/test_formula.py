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
    assert ExampleCubic().param_names == ("p1",)


@pytest.mark.usefixtures("isolated_formula_registry")
def test_param_names_must_be_a_tuple():
    """`param_names` given as 1 string, as when the parentheses around 1 name lack the comma, is rejected."""
    with pytest.raises(TypeError, match="must be a tuple of names"):
        _define_formula("p1")


@pytest.mark.usefixtures("isolated_formula_registry")
@pytest.mark.parametrize("name", ["", "1x", "a-b", "a b"])
def test_param_name_must_be_an_identifier(name):
    """A name that is no Python identifier, which a hook's signature cannot hold, is rejected."""
    with pytest.raises(ValueError, match="Python identifier"):
        _define_formula((name,))
