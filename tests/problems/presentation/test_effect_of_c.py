import math

import pytest

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamAxis, ParamProductGrid, ParamRecipe
from sunnbear._core.problems.presentation import (
    CurveShiftsPerUnitOfC,
    EffectOfC,
    FormulaPresentationRegistry,
    OtherEffectOfC,
    ScalesX,
    ShiftsOrStretchesX,
    ShiftsSinePhase,
    ShiftsXOrY,
)
from tests.problems.helpers.curve_shifts_check import follows_curve_shifts
from tests.problems.helpers.effect_of_c_check import follows_declared_effect_of_c, follows_effect_of_c
from tests.problems.helpers.example_formulas import ExampleCubic, ExampleCubicPresentation, ExampleOddPower
from tests.problems.helpers.presentations import define_presentation

# ==================================================================================================
#  The ways of applying c
# ==================================================================================================
# _SENTENCE_CASES holds at least 1 declaration of each subclass of EffectOfC, with its sentence
_SENTENCE_CASES = [
    (ShiftsXOrY(x_shift_per_unit_of_c=1.0), "Shifts the function along the x-axis."),
    (ShiftsXOrY(y_shift_per_unit_of_c=1.0), "Shifts the function along the y-axis."),
    (
        ShiftsXOrY(x_shift_per_unit_of_c=1.0, y_shift_per_unit_of_c=2.0),
        "Shifts the function along the x-axis and the y-axis.",
    ),
    (ScalesX(), "Scales the function along the x-axis."),
    (
        ShiftsOrStretchesX(),
        "Shifts the function along the x-axis, or stretches it about an end of its domain when the shift would "
        "move that end toward the nearer bound of the interval.",
    ),
    (ShiftsSinePhase(), "Shifts the phase of the sine."),
    (OtherEffectOfC(sentence="Rotates the function."), "Rotates the function."),
]


@pytest.mark.parametrize("effect_of_c, expected", _SENTENCE_CASES)
def test_every_way_has_a_sentence(effect_of_c, expected):
    """Each way of applying ``c`` gives its sentence for a reader."""
    assert effect_of_c.sentence == expected


def test_the_sentence_cases_cover_every_way():
    """`_SENTENCE_CASES` holds at least 1 declaration of every subclass of `EffectOfC`."""
    assert {type(effect_of_c) for effect_of_c, _ in _SENTENCE_CASES} == set(EffectOfC.__subclasses__())


def test_a_shift_along_neither_axis_is_rejected():
    """`ShiftsXOrY` without an amount along either axis raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="ShiftsXOrY needs a shift"):
        ShiftsXOrY()


@pytest.mark.parametrize(
    "effect_of_c, expected",
    [
        (
            ShiftsXOrY(x_shift_per_unit_of_c=10.0),
            CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=10.0, y_shift_per_unit_of_c=0.0),
        ),
        (
            ShiftsXOrY(y_shift_per_unit_of_c=-1.0),
            CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.0, y_shift_per_unit_of_c=-1.0),
        ),
        (
            ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 1 / (n * n)),
            CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.25, y_shift_per_unit_of_c=0.0),
        ),
        (
            ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale, y_shift_per_unit_of_c=lambda n, c_scale: n),
            CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=100.0, y_shift_per_unit_of_c=2.0),
        ),
        (ScalesX(), None),
        (ShiftsOrStretchesX(), None),
        (ShiftsSinePhase(), None),
        (OtherEffectOfC(sentence="Rotates the function."), None),
    ],
)
def test_curve_shifts_follow_the_declared_amounts(effect_of_c, expected):
    """A `ShiftsXOrY` gives its amounts at the parameter values, 0 along an axis that it does not shift; every other way
    gives no shifts."""
    # --- act --------------------------
    shifts = effect_of_c.compute_curve_shifts_per_unit_of_c({"n": 2.0, "c_scale": 100.0})

    # --- assert -----------------------
    assert shifts == expected


def test_an_amount_that_names_parameters_of_the_formula_passes_the_check():
    """`ShiftsXOrY.validate_against_param_names` accepts amounts whose functions name only parameters of the formula."""
    # --- arrange ----------------------
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda n: 1 / n, y_shift_per_unit_of_c=lambda c_scale, n: c_scale)

    # --- act / assert -----------------
    effect_of_c.validate_against_param_names(("n", "c_scale"))


@pytest.mark.parametrize(
    "amount, match",
    [
        (lambda m: m, r"names the parameters \['m'\]"),
        (lambda *params: params[0], r"\*args or \*\*kwargs"),
    ],
)
def test_an_amount_must_name_parameters_of_the_formula(isolated_formula_registry, amount, match):
    """Defining a presentation raises `ValueError` where the function that gives its shift's amount names a parameter
    that the formula does not declare, or takes ``*args``."""

    # --- arrange ----------------------
    class ShiftedLine(Formula):
        """This formula is the line ``x - c/n``."""

        number = (99, 902)
        name = "Shifted line"
        param_names = ("n",)

        @staticmethod
        def parametrized_fun(x: float, c: float, n: float) -> float:
            """Return ``x - c/n``."""
            return x - c / n

        def interval_bounds(self, n: float) -> tuple[float, float]:
            """Return the interval ``[-1, 1]``."""
            return (-1.0, 1.0)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return the single value ``n = 1``."""
            return (ParamProductGrid(axes=(ParamAxis("n", 1.0, 1.0, 1.0),)),)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=match):
        define_presentation(ShiftedLine, effect_of_c=ShiftsXOrY(x_shift_per_unit_of_c=amount))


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
# r at c = 0 to y. The maps of `ShiftsOrStretchesX` treat the bump as defined on a domain with lower end 0: the
# half-line x >= 0, or [0, 1]. For c > 0, they stretch x about 0; for c < 0, they:
# - shift x on a half-line domain;
# - stretch x about the upper end 1 of a bounded domain [0, 1].
_BUMP_MAPS = {
    "shift": (ShiftsXOrY(x_shift_per_unit_of_c=1.0), lambda x, c, r: x - c),
    "stretch about 0": (ScalesX(), lambda x, c, r: x * r / (r + c)),
    "shift or stretch on a half-line domain": (ShiftsOrStretchesX(), _stretch_about_0_or_shift),
    "shift or stretch on a bounded domain": (ShiftsOrStretchesX(), _stretch_about_0_or_1),
}
# _JUDGED_WAYS holds 1 declaration of each way that follows_effect_of_c judges; the check ignores the amounts
_JUDGED_WAYS = (
    ShiftsXOrY(x_shift_per_unit_of_c=1.0),
    ShiftsXOrY(y_shift_per_unit_of_c=1.0),
    ScalesX(),
    ShiftsOrStretchesX(),
)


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
            param_names = ("r",)
            jit = False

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
                which the checks of a shift along x and of `ScalesX` cannot tell from a real shift.
                """
                return (ParamProductGrid(axes=(ParamAxis("r", 0.3, 0.3, 1.0),)),)

            test_cases = (FormulaTestCase.value(params={"r": 0.3}, x=0.3, c=0.0, expected=0.0),)

        define_presentation(MovedBump, effect_of_c=declared_effect_of_c)
        return MovedBump


def _is_same_way(effect_of_c: EffectOfC, other: EffectOfC) -> bool:
    """Return whether 2 declarations are the same way of applying ``c``, along the same axes, whatever their
    amounts."""
    if isinstance(effect_of_c, ShiftsXOrY) and isinstance(other, ShiftsXOrY):
        is_same_x = (effect_of_c.x_shift_per_unit_of_c is None) == (other.x_shift_per_unit_of_c is None)
        is_same_y = (effect_of_c.y_shift_per_unit_of_c is None) == (other.y_shift_per_unit_of_c is None)
        return is_same_x and is_same_y
    else:
        return type(effect_of_c) is type(other)


@pytest.mark.parametrize("effect_of_c", _JUDGED_WAYS)
def test_check_accepts_the_declared_way_and_the_way_that_includes_it(formula_cls, effect_of_c):
    """`follows_effect_of_c` accepts the formula's way of applying ``c``, also accepts `ShiftsOrStretchesX` for a
    formula that only shifts or only scales x, and rejects the other ways."""
    # --- arrange ----------------------
    candidate = formula_cls().build_all_candidates()[-1]

    # --- act / assert -----------------
    declared_effect_of_c = FormulaPresentationRegistry.presentation_of(candidate.formula).effect_of_c
    # `ShiftsOrStretchesX` includes a way that only scales x or only shifts x, on each side of c = 0; the amount 1.0
    # stands for any shift of x, because `_is_same_way` ignores amounts
    if isinstance(declared_effect_of_c, ScalesX):
        is_special_case_of_shifts_or_stretches_x = True
    else:
        is_special_case_of_shifts_or_stretches_x = _is_same_way(
            declared_effect_of_c, ShiftsXOrY(x_shift_per_unit_of_c=1.0)
        )
    if isinstance(effect_of_c, ShiftsOrStretchesX) and is_special_case_of_shifts_or_stretches_x:
        is_accepted = True
    else:
        is_accepted = _is_same_way(effect_of_c, declared_effect_of_c)
    assert follows_effect_of_c(candidate, effect_of_c) == is_accepted


@pytest.mark.parametrize(
    "effect_of_c",
    [
        ShiftsXOrY(x_shift_per_unit_of_c=1.0, y_shift_per_unit_of_c=1.0),
        ShiftsSinePhase(),
        OtherEffectOfC(sentence="Rotates the function."),
    ],
)
def test_check_rejects_a_way_that_it_does_not_judge(effect_of_c):
    """`follows_effect_of_c` raises `ValueError` for a shift along both axes, for `ShiftsSinePhase` and for
    `OtherEffectOfC`."""
    # --- arrange ----------------------
    candidate = ExampleCubic().build_all_candidates()[-1]

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="does not judge"):
        follows_effect_of_c(candidate, effect_of_c)


def test_each_formula_follows_its_declared_way(formula_cls):
    """`follows_declared_effect_of_c` accepts a formula that applies ``c`` as its presentation declares."""
    assert follows_declared_effect_of_c(formula_cls().build_all_candidates()[-1]) is True


@pytest.mark.parametrize(
    "effect_of_c, expected",
    [
        # the way is right, so only the check of the declared shifts rejects the wrong amount
        (ShiftsXOrY(y_shift_per_unit_of_c=-2.0), False),
        (ScalesX(), False),
        (ShiftsSinePhase(), None),
        (OtherEffectOfC(sentence="Rotates the function."), None),
    ],
)
def test_the_declared_way_decides_which_check_runs(monkeypatch, effect_of_c, expected):
    """`follows_declared_effect_of_c` checks the exact shifts where they are declared, and can't judge a way that states
    no change of the function's values."""
    # --- arrange ----------------------
    monkeypatch.setattr(ExampleCubicPresentation, "effect_of_c", effect_of_c)

    # --- act / assert -----------------
    assert follows_declared_effect_of_c(ExampleCubic().build_all_candidates()[-1]) is expected


# ==================================================================================================
#  The check of a formula's declared shifts
# ==================================================================================================
@pytest.mark.parametrize(
    "formula_cls, shifts, expected",
    [
        (ExampleCubic, CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.0, y_shift_per_unit_of_c=-1.0), True),
        (ExampleCubic, CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.0, y_shift_per_unit_of_c=1.0), False),
        (ExampleCubic, CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.1, y_shift_per_unit_of_c=-1.0), False),
        (ExampleOddPower, CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.0, y_shift_per_unit_of_c=-1.0), True),
        (ExampleOddPower, CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=0.0, y_shift_per_unit_of_c=0.0), None),
    ],
)
def test_check_of_shifts_accepts_only_the_formula_s_shifts(formula_cls, shifts, expected):
    """`follows_curve_shifts` accepts the shifts by which the formula's curve moves, rejects others, and cannot
    judge shifts of 0."""
    # --- arrange ----------------------
    candidate = formula_cls().build_all_candidates()[-1]

    # --- act / assert -----------------
    assert follows_curve_shifts(candidate, shifts) is expected


@pytest.mark.parametrize("x_shift_per_unit_of_c, expected", [(1.0, True), (1.01, False)])
def test_check_of_shifts_judges_a_shift_along_x(isolated_formula_registry, x_shift_per_unit_of_c, expected):
    """`follows_curve_shifts` accepts the shift along x of a formula that shifts x by ``c``, and rejects a shift that is
    1 % larger."""
    # --- arrange ----------------------
    to_y = _BUMP_MAPS["shift"][1]

    class ShiftedBump(Formula):
        """This formula is the bump ``y*exp(-y) - 0.3*exp(-0.3)``, with ``y = x - c``."""

        number = (99, 903)
        name = "Shifted bump"
        jit = False

        @staticmethod
        def parametrized_fun(x: float, c: float) -> float:
            """Return ``y*exp(-y) - 0.3*exp(-0.3)``, with ``y = x - c``."""
            y = to_y(x, c, 0.3)
            return y * math.exp(-y) - 0.3 * math.exp(-0.3)

        def interval_bounds(self) -> tuple[float, float]:
            """Return the interval ``[0.15, 0.45]``."""
            return (0.15, 0.45)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return no recipe, since the formula has no parameters."""
            return ()

    candidate = ShiftedBump().build_all_candidates()[0]

    # --- act / assert -----------------
    assert (
        follows_curve_shifts(
            candidate, CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=x_shift_per_unit_of_c, y_shift_per_unit_of_c=0.0)
        )
        is expected
    )


def test_check_of_shifts_accepts_a_step_whose_shifted_x_rounds_differently(isolated_formula_registry):
    """`follows_curve_shifts` accepts a step function whose code computes its shifted x in another order than
    ``x - s*c``, so that, at an x-value next to the step, the 2 sides of the check's equation can evaluate f on opposite
    sides of the step."""

    # --- arrange ----------------------
    class ShiftedStep(Formula):
        """This formula is the step ``floor(x - c/3) + 0.5``."""

        number = (99, 904)
        name = "Shifted step"
        jit = False

        @staticmethod
        def parametrized_fun(x: float, c: float) -> float:
            """Return ``floor(x - c/3) + 0.5``."""
            return math.floor(x - c / 3) + 0.5

        def interval_bounds(self) -> tuple[float, float]:
            """Return the interval ``[-1.5, 1.5]``."""
            return (-1.5, 1.5)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return no recipe, since the formula has no parameters."""
            return ()

    candidate = ShiftedStep().build_all_candidates()[0]

    # --- act / assert -----------------
    assert (
        follows_curve_shifts(candidate, CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=1 / 3, y_shift_per_unit_of_c=0.0))
        is True
    )


@pytest.mark.parametrize("x_shift_per_unit_of_c, expected", [(1.0, True), (-1.0, False)])
def test_check_of_shifts_rejects_a_wrong_shift_of_a_periodic_function(
    isolated_formula_registry, x_shift_per_unit_of_c, expected
):
    """`follows_curve_shifts` rejects the opposite shift of a sawtooth with period 1 on an interval 2.5 periods wide;
    values of ``c`` that move the curve by multiples of 0.2 of the interval would not reject it, because there the
    wrong shift moves the curve by a whole number of periods."""

    # --- arrange ----------------------
    class ShiftedSawtooth(Formula):
        """This formula is the sawtooth ``u - floor(u + 0.5)``, with ``u = x - c``."""

        number = (99, 907)
        name = "Shifted sawtooth"
        jit = False

        @staticmethod
        def parametrized_fun(x: float, c: float) -> float:
            """Return ``u - floor(u + 0.5)``, with ``u = x - c``."""
            u = x - c
            return u - math.floor(u + 0.5)

        def interval_bounds(self) -> tuple[float, float]:
            """Return the interval ``[-1.25, 1.25]``."""
            return (-1.25, 1.25)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return no recipe, since the formula has no parameters."""
            return ()

    candidate = ShiftedSawtooth().build_all_candidates()[0]

    # --- act / assert -----------------
    assert (
        follows_curve_shifts(
            candidate, CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=x_shift_per_unit_of_c, y_shift_per_unit_of_c=0.0)
        )
        is expected
    )


def test_check_of_shifts_accepts_a_curve_that_is_constant_up_to_rounding(isolated_formula_registry):
    """`follows_curve_shifts` accepts the shift of a narrow bell on a wide interval: where ``c`` moves the bell out of
    the interval, f is constant there up to rounding error, and the 2 sides of the check's equation differ by that
    error."""

    # --- arrange ----------------------
    class ShiftedNarrowBell(Formula):
        """This formula is ``1/(1 + t^2) - 0.8`` as 1 fraction, with ``t = x/3 - c/3``."""

        number = (99, 905)
        name = "Shifted narrow bell"
        jit = False

        @staticmethod
        def parametrized_fun(x: float, c: float) -> float:
            """Return ``(0.25 - t^2)/(1.25*(1 + t^2))``, with ``t = x/3 - c/3``."""
            t = x / 3 - c / 3
            return (0.25 - t * t) / (1.25 * (1.0 + t * t))

        def interval_bounds(self) -> tuple[float, float]:
            """Return the interval ``[0, 10^9]``."""
            return (0.0, 1e9)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return no recipe, since the formula has no parameters."""
            return ()

    candidate = ShiftedNarrowBell().build_all_candidates()[0]

    # --- act / assert -----------------
    assert (
        follows_curve_shifts(candidate, CurveShiftsPerUnitOfC(x_shift_per_unit_of_c=1.0, y_shift_per_unit_of_c=0.0))
        is True
    )
