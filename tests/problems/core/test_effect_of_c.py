import math
from collections.abc import Callable

import pytest

from sunnbear._core.problems.core import (
    EffectOfC,
    Formula,
    FormulaParam,
    FormulaTestCase,
    ParamAxis,
    ParamProductGrid,
    ParamRecipe,
)
from tests.problems.helpers.effect_of_c_check import follows_effect_of_c
from tests.problems.helpers.example_formulas import ExampleCubic, ExampleOddPower


def test_every_member_has_a_sentence():
    """Each way of applying ``c`` gives its sentence for a reader."""
    assert [effect.sentence for effect in EffectOfC] == [
        "Shifts the function along the x-axis.",
        "Shifts the function along the y-axis.",
        "Scales the function along the x-axis.",
        "Shifts the function along the x-axis, but stretches it about an end of its domain where the shift would "
        "move that end toward the interval's bound.",
    ]


@pytest.mark.parametrize("formula_cls", [ExampleCubic, ExampleOddPower])
@pytest.mark.parametrize("effect_of_c", list(EffectOfC))
def test_check_accepts_only_the_declared_way(formula_cls, effect_of_c):
    """`follows_effect_of_c` accepts the example formula's way of applying ``c``, and rejects the other ways."""
    # --- arrange ----------------------
    candidate = formula_cls().build_all_candidates()[-1]

    # --- act / assert -----------------
    assert follows_effect_of_c(candidate, effect_of_c) == (effect_of_c is formula_cls.effect_of_c)


# ==================================================================================================
#  A bump that c moves along x
# ==================================================================================================
# Each map takes x, c and the root r at c = 0 to the bump's own x-axis. The domain-aware maps stretch x about the
# domain's lower end 0 for c > 0, and for c < 0 shift x on a half-line domain or stretch it about the upper end 1 of a
# bounded domain [0, 1]. The bump's root lies off the middle of [0, 1]: at r = 1/2, the bounded domain's 2 stretches
# average to a shift, which the central differences of the other ways' checks cannot tell from a shift.
_BUMP_MAPS: dict[str, tuple[EffectOfC, Callable[[float, float, float], float]]] = {
    "shift": (EffectOfC.SHIFTS_X, lambda x, c, r: x - c),
    "scaling about 0": (EffectOfC.SCALES_X, lambda x, c, r: x * r / (r + c)),
    "half-line domain": (
        EffectOfC.SHIFTS_X_DOMAIN_AWARE,
        lambda x, c, r: x * r / (r + c) if c > 0.0 else x - c,
    ),
    "bounded domain": (
        EffectOfC.SHIFTS_X_DOMAIN_AWARE,
        lambda x, c, r: x * r / (r + c) if c > 0.0 else 1.0 - (1.0 - x) * (1.0 - r) / (1.0 - r - c),
    ),
}


@pytest.fixture(params=list(_BUMP_MAPS))
def moved_bump_cls(request: pytest.FixtureRequest, isolated_formula_registry: None) -> type[Formula]:
    """Define the bump ``y*exp(-y) - r*exp(-r)`` on ``[r/2, 3*r/2]``, with ``y`` from 1 map of `_BUMP_MAPS`."""
    declared_effect_of_c, to_bump_axis = _BUMP_MAPS[request.param]

    class MovedBump(Formula):
        number = (99, 901)
        name = "Moved bump"
        params = (FormulaParam("r"),)
        jit = False
        effect_of_c = declared_effect_of_c

        @staticmethod
        def parametrized_fun(x: float, c: float, r: float) -> float:
            """Evaluate the bump at ``y``, the map's value of ``x``, minus its value at ``r``."""
            y = to_bump_axis(x, c, r)
            return y * math.exp(-y) - r * math.exp(-r)

        def interval_bounds(self, r: float) -> tuple[float, float]:
            """Return the interval ``[r/2, 3*r/2]``."""
            return (0.5 * r, 1.5 * r)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return the single root ``r = 0.3``."""
            return (ParamProductGrid(axes=(ParamAxis("r", 0.3, 0.3, 1.0),)),)

        test_cases = (FormulaTestCase.value(params={"r": 0.3}, x=0.3, c=0.0, expected=0.0),)

    return MovedBump


@pytest.mark.parametrize("effect_of_c", list(EffectOfC))
def test_check_accepts_only_the_declared_way_of_moving_x(moved_bump_cls, effect_of_c):
    """`follows_effect_of_c` accepts the bump's way of moving x, a shift, a scaling or a stretch about a domain end on
    1 side of ``c = 0``, and rejects the other ways."""
    # --- arrange ----------------------
    candidate = moved_bump_cls().build_all_candidates()[-1]

    # --- act / assert -----------------
    assert follows_effect_of_c(candidate, effect_of_c) == (effect_of_c is moved_bump_cls.effect_of_c)
