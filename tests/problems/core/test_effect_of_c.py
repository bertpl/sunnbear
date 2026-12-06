import math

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
        "Shifts the function along the x-axis, or stretches it about an end of its domain when the shift would move "
        "that end toward the nearer bound of the interval.",
    ]


# ==================================================================================================
#  The check of how a formula applies c
# ==================================================================================================
def _stretch_about_0_or_shift(x: float, c: float, r: float) -> float:
    """Return x stretched about 0 for ``c > 0``, and shifted by ``c`` for ``c <= 0``; either way, the root ``r`` moves
    to ``r + c``."""
    if c > 0.0:
        return x * r / (r + c)
    else:
        return x - c


def _stretch_about_0_or_1(x: float, c: float, r: float) -> float:
    """Return x stretched about 0 for ``c > 0``, and about 1 for ``c <= 0``; either way, the root ``r`` moves to
    ``r + c``."""
    if c > 0.0:
        return x * r / (r + c)
    else:
        return 1.0 - (1.0 - x) * (1.0 - r) / (1.0 - r - c)


# The test formula is the bump y*exp(-y) - r*exp(-r), with y computed from x by a map. Each map takes x, c and the root
# r at c = 0 to y. The domain-aware maps treat the bump as defined on a domain with lower end 0: the half-line x >= 0,
# or [0, 1]. For c > 0, they stretch x about 0; for c < 0, they:
# - shift x on a half-line domain;
# - stretch x about the upper end 1 of a bounded domain [0, 1].
_BUMP_MAPS = {
    "shift": (EffectOfC.SHIFTS_X, lambda x, c, r: x - c),
    "stretch about 0": (EffectOfC.SCALES_X, lambda x, c, r: x * r / (r + c)),
    "domain-aware shift on a half-line domain": (EffectOfC.SHIFTS_X_DOMAIN_AWARE, _stretch_about_0_or_shift),
    "domain-aware shift on a bounded domain": (EffectOfC.SHIFTS_X_DOMAIN_AWARE, _stretch_about_0_or_1),
}


@pytest.fixture(params=[ExampleCubic, ExampleOddPower, *_BUMP_MAPS])
def formula_cls(request: pytest.FixtureRequest) -> type[Formula]:
    """Return an example formula, or define the bump ``y*exp(-y) - r*exp(-r)`` on ``[r/2, 3*r/2]``, with ``y`` from 1
    map of `_BUMP_MAPS`."""
    if isinstance(request.param, type):
        return request.param
    else:
        request.getfixturevalue("isolated_formula_registry")
        declared_effect_of_c, to_y = _BUMP_MAPS[request.param]

        class MovedBump(Formula):
            """A formula whose ``c`` moves the bump ``y*exp(-y) - r*exp(-r)`` by 1 map of `_BUMP_MAPS`."""

            number = (99, 901)
            name = "Moved bump"
            params = (FormulaParam("r"),)
            jit = False
            effect_of_c = declared_effect_of_c

            @staticmethod
            def parametrized_fun(x: float, c: float, r: float) -> float:
                """Return ``y*exp(-y) - r*exp(-r)``, with ``y`` the map's value of ``x``."""
                y = to_y(x, c, r)
                return y * math.exp(-y) - r * math.exp(-r)

            def interval_bounds(self, r: float) -> tuple[float, float]:
                """Return the interval ``[r/2, 3*r/2]``."""
                return (0.5 * r, 1.5 * r)

            def recipes(self) -> tuple[ParamRecipe, ...]:
                """Return the single parameter value ``r = 0.3``, which puts the root at ``x = 0.3``.

                The root lies off the middle of ``[0, 1]``: at ``r = 1/2``, a central difference in c combines the
                stretch about 0 for ``c > 0`` with the stretch about 1 for ``c < 0`` into the difference of a shift,
                which the checks of `EffectOfC.SHIFTS_X` and `EffectOfC.SCALES_X` cannot tell from a real shift.
                """
                return (ParamProductGrid(axes=(ParamAxis("r", 0.3, 0.3, 1.0),)),)

            test_cases = (FormulaTestCase.value(params={"r": 0.3}, x=0.3, c=0.0, expected=0.0),)

        return MovedBump


@pytest.mark.parametrize("effect_of_c", list(EffectOfC))
def test_check_accepts_only_the_declared_way(formula_cls, effect_of_c):
    """`follows_effect_of_c` accepts the formula's way of applying ``c``, and rejects the other ways."""
    # --- arrange ----------------------
    candidate = formula_cls().build_all_candidates()[-1]

    # --- act / assert -----------------
    assert follows_effect_of_c(candidate, effect_of_c) == (effect_of_c is formula_cls.effect_of_c)
