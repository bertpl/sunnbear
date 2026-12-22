"""Each formula of category 1 follows the rules of its category for the parameter ``c``, and each modified formula
and category of subcategory 1.99 matches its published one.
"""

import ast
import inspect
import math
import textwrap

import pytest

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize, load_mc_tuples
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation.check2_c_range_calibration import (
    calibrate_c_range,
)
from sunnbear._core.problems.catalog.c01_published_test_problems import PublishedTestProblems
from sunnbear._core.problems.catalog.c01_published_test_problems.c99_modified_published_test_problems import (
    ModifiedPublishedTestProblems,
)
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.presentation import (
    CurveShiftsPerUnitOfC,
    EffectOfC,
    ScalesX,
    ShiftsOrStretchesX,
    ShiftsSinePhase,
    ShiftsXOrY,
)
from tests.problems.helpers.presentations import presentation_of_shipped_formula


def _declares_x_shift_only(formula) -> bool:
    """Return whether `formula`'s presentation declares a shift along x and no shift along y."""
    effect_of_c = presentation_of_shipped_formula(formula).effect_of_c
    if isinstance(effect_of_c, ShiftsXOrY):
        return effect_of_c.y_shift_per_unit_of_c is None
    else:
        return False


_CATEGORY_1_FORMULAS = [formula for formula in FormulaRegistry.formulas() if formula.number[0] == 1]
# _PUBLISHED_FORMULAS are the formulas of category 1 outside subcategory 1.99, and _MODIFIED_FORMULAS those inside it.
_PUBLISHED_FORMULAS = [formula for formula in _CATEGORY_1_FORMULAS if formula.number[1] != 99]
_MODIFIED_FORMULAS = [formula for formula in _CATEGORY_1_FORMULAS if formula.number[1] == 99]
# _FORMULAS_WITHOUT_SINE_PHASE_SHIFT are the formulas of category 1 whose effect of c `_effects_of_c_followed` can
# detect: it compares the formula's value at c with its value at c = 0, and that comparison cannot show a shift of a
# sine's phase, so only the formula's own test cases check a `ShiftsSinePhase`
_FORMULAS_WITHOUT_SINE_PHASE_SHIFT = [
    formula
    for formula in _CATEGORY_1_FORMULAS
    if not isinstance(presentation_of_shipped_formula(formula).effect_of_c, ShiftsSinePhase)
]
# _PUBLISHED_FORMULAS_WITHOUT_X_SHIFT are the published formulas that declare another effect of c than the shift along
# x, by the exception to category 1's rule
_PUBLISHED_FORMULAS_WITHOUT_X_SHIFT = [
    formula for formula in _PUBLISHED_FORMULAS if not _declares_x_shift_only(formula)
]


# ==================================================================================================
#  Fixtures
# ==================================================================================================
@pytest.fixture(scope="module")
def mc_tuples():
    """Return the largest size of the shipped Monte Carlo tuple set, which supplies the c-values for c-range
    calibration."""
    return load_mc_tuples(max(MCTuplesSize))


# ==================================================================================================
#  Modified test problems
# ==================================================================================================
@pytest.mark.parametrize("formula", _MODIFIED_FORMULAS, ids=lambda formula: formula.label)
def test_modified_formula_has_its_published_formula(formula):
    """Formula 1.99.x.y.z modifies formula 1.x.y.z, which exists with the same name and location in the publication."""
    # --- arrange ----------------------
    published_formulas = {published_formula.number: published_formula for published_formula in _PUBLISHED_FORMULAS}

    # --- act --------------------------
    published_formula = published_formulas.get(ModifiedPublishedTestProblems().original_formula_number(formula.number))

    # --- assert -----------------------
    assert published_formula is not None
    assert formula.name == published_formula.name
    location_in_publication = presentation_of_shipped_formula(published_formula).location_in_publication
    assert presentation_of_shipped_formula(formula).location_in_publication == location_in_publication


@pytest.mark.parametrize(
    "category",
    [category for category in FormulaRegistry.categories() if category.number[:2] == (1, 99) and category.number[2:]],
    ids=lambda category: category.label,
)
def test_modified_category_has_the_name_of_its_published_category(category):
    """Category 1.99.x or 1.99.x.y has the name of category 1.x or 1.x.y."""
    # --- arrange ----------------------
    categories = {
        registered_category.number: registered_category for registered_category in FormulaRegistry.categories()
    }

    # --- act --------------------------
    published_category = categories[(1, *category.number[2:])]

    # --- assert -----------------------
    assert category.name == published_category.name


# ==================================================================================================
#  The effect of c
# ==================================================================================================
@pytest.mark.parametrize("formula", _CATEGORY_1_FORMULAS, ids=lambda formula: formula.label)
def test_category_1_formula_declares_an_effect_of_c_of_category_1(formula):
    """A formula of category 1 declares 1 of the effects of ``c`` of `PublishedTestProblems.effect_of_c_types`."""
    # --- act --------------------------
    effect_of_c = presentation_of_shipped_formula(formula).effect_of_c

    # --- assert -----------------------
    assert isinstance(effect_of_c, PublishedTestProblems.effect_of_c_types)


@pytest.mark.parametrize("formula", _FORMULAS_WITHOUT_SINE_PHASE_SHIFT, ids=lambda formula: formula.label)
@pytest.mark.parametrize("c", [0.1, -0.1])
def test_category_1_formula_applies_c_as_it_declares(formula, c):
    """A formula of category 1 applies ``c`` as its `effect_of_c` declares; a shift along x moves x by ``c_scale*c``,
    and the formula declares that shift along x and no shift along y."""
    # --- arrange ----------------------
    presentation = presentation_of_shipped_formula(formula)
    effect_name = _effect_of_c_name(presentation.effect_of_c)

    for candidate in formula.build_all_candidates():
        # --- act ----------------------
        effects = _effects_of_c_followed(candidate, c)
        shifts = presentation.compute_curve_shifts_per_unit_of_c(candidate.id.param_values)

        # --- assert -------------------
        assert effect_name in effects, candidate.id
        if effect_name == "shifts x":
            assert shifts == CurveShiftsPerUnitOfC(
                x_shift_per_unit_of_c=PublishedTestProblems.c_scale(candidate.a, candidate.b),
                y_shift_per_unit_of_c=0.0,
            ), candidate.id


@pytest.mark.parametrize("formula", _PUBLISHED_FORMULAS_WITHOUT_X_SHIFT, ids=lambda formula: formula.label)
def test_published_formula_without_x_shift_calibrates_only_with_its_own_effect(formula, mc_tuples):
    """A published formula declares another effect of ``c`` than the shift along x only where c-range calibration
    rejects the shift along x for at least 1 of its candidates and accepts the formula's own effect for that
    candidate, as category 1's rule allows.

    At ``c = 0``, a published formula is the published function, whatever its effect of ``c``, so
    ``f(x - c_scale*c, 0)`` is the function that the formula would have under the shift along x. A candidate that
    calibration rejects with either effect, such as one whose function has no sign change on its interval, does not
    count.

    The test fails when a change of the Monte Carlo tuple set or of calibration lets the shift along x pass, and the
    formula no longer needs its exception.
    """
    # --- arrange / act ----------------
    needs_own_effect = []
    for candidate in formula.build_all_candidates():
        c_scale = PublishedTestProblems.c_scale(candidate.a, candidate.b)

        def xc_fun_with_x_shift(x, c, xc_fun=candidate.xc_fun, c_scale=c_scale):
            """Return the candidate's function at ``c = 0``, shifted along x by ``c_scale*c``."""
            return xc_fun(x - c_scale * c, 0.0)

        verdict_with_x_shift = calibrate_c_range(xc_fun_with_x_shift, candidate.a, candidate.b, mc_tuples=mc_tuples)
        verdict_with_own_effect = calibrate_c_range(candidate.xc_fun, candidate.a, candidate.b, mc_tuples=mc_tuples)
        needs_own_effect.append(isinstance(verdict_with_x_shift, str) and not isinstance(verdict_with_own_effect, str))

    # --- assert -----------------------
    assert any(needs_own_effect)


@pytest.mark.parametrize(
    "effect_of_c, expected",
    [
        (ShiftsXOrY(x_shift_per_unit_of_c=1.0), "shifts x"),
        (ShiftsXOrY(y_shift_per_unit_of_c=1.0), "adds to f"),
        (ScalesX(), "scales x"),
    ],
)
def test_effect_of_c_name_names_each_effect_of_category_1(effect_of_c, expected):
    """`_effect_of_c_name` gives each effect of ``c`` of `PublishedTestProblems.effect_of_c_types` its name in
    `_effects_of_c_followed`."""
    assert _effect_of_c_name(effect_of_c) == expected


@pytest.mark.parametrize("effect_of_c", [ShiftsOrStretchesX(), ShiftsSinePhase()])
def test_effect_of_c_name_rejects_an_effect_that_effects_of_c_followed_does_not_detect(effect_of_c):
    """`_effect_of_c_name` raises `ValueError` for `ShiftsOrStretchesX`, which `PublishedTestProblems.effect_of_c_types`
    does not hold, and for `ShiftsSinePhase`, which a comparison with the formula at ``c = 0`` does not show."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="does not detect"):
        _effect_of_c_name(effect_of_c)


@pytest.mark.parametrize("formula", _CATEGORY_1_FORMULAS, ids=lambda formula: formula.label)
def test_category_1_formula_c_scale_is_power_of_10_nearest_interval_width(formula):
    """A formula of category 1 that shifts x multiplies ``c`` by ``PublishedTestProblems.c_scale`` of its interval.

    The test reads the factor from the code of ``parametrized_fun``, because a test that compares shifted values
    cannot see a number that is 1 float step off, such as ``0.09999999999999999`` for ``0.1``: the shifted x-values
    round to the same float. A formula that declares another effect of ``c`` than the shift along x has no ``c_scale``
    factor in its code.
    """
    # --- arrange ----------------------
    tree = ast.parse(textwrap.dedent(inspect.getsource(type(formula).parametrized_fun)))
    if _declares_x_shift_only(formula):
        shifting_candidates = formula.build_all_candidates()
    else:
        shifting_candidates = []

    # --- act --------------------------
    factors = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.BinOp)
            and isinstance(node.op, ast.Mult)
            and isinstance(node.right, ast.Name)
            and node.right.id == "c"
        ):
            factors.append(node.left)

    # --- assert -----------------------
    if shifting_candidates:
        assert len(factors) == 1
    else:
        assert factors == []
    for candidate in shifting_candidates:
        c_scale = PublishedTestProblems.c_scale(candidate.a, candidate.b)
        if isinstance(factors[0], ast.Name):
            params = dict(zip(candidate.id.param_names, candidate.id.param_values, strict=True))
            assert factors[0].id == "c_scale"
            assert params["c_scale"] == c_scale, candidate.id
        else:
            assert ast.literal_eval(factors[0]) == c_scale, candidate.id


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _effect_of_c_name(effect_of_c: EffectOfC) -> str:
    """Return the name in `_effects_of_c_followed` of the effect of `effect_of_c`.

    Raises:
        ValueError: If `_effects_of_c_followed` does not detect the effect: an effect that
            `PublishedTestProblems.effect_of_c_types` does not hold, or `ShiftsSinePhase`.
    """
    match effect_of_c:
        case ShiftsXOrY(y_shift_per_unit_of_c=None):
            return "shifts x"
        case ShiftsXOrY(x_shift_per_unit_of_c=None):
            return "adds to f"
        case ScalesX():
            return "scales x"
        case _:
            raise ValueError(f"_effects_of_c_followed does not detect {effect_of_c!r}.")


def _effects_of_c_followed(candidate, c):
    """Return the names of the effects of ``c`` that a test problem follows at `c`.

    The effects are those of `PublishedTestProblems.effect_of_c_types` that a comparison with the formula at ``c = 0``
    detects, which excludes `ShiftsSinePhase`. For each effect,
    `_effects_of_c_followed` compares the value at `c` with a value at ``c = 0``. Evaluating the formula at ``c = 0``
    repeats the formula's own float arithmetic, so the 2 values are equal exactly where the formula has that effect:

    - "shifts x": it subtracts ``c_scale*c`` from x, as the formula does;
    - "adds to f": the formula adds ``c`` as its last operation;
    - "scales x": it scales x with the formula's own operations; only for an interval right of 0.

    The x-value lies at 0.6 of the interval, in log scale for "scales x", so that the shifted or scaled x-values stay in
    the interval for every `c` between -0.1 and 0.1. ``c_scale`` is at most about 3.2 times the interval's width, so a
    shift moves x by at most about 0.32 of the width; a scaling moves x by at most 0.1 of the interval's width in log
    scale.
    """
    a, b = candidate.a, candidate.b
    x_linear = a + 0.6 * (b - a)
    # each effect maps to a tuple of:
    # - the x-value;
    # - the x-value at c = 0 that gives the same function value;
    # - the offset to add to the value at c = 0.
    comparisons = {
        "shifts x": (x_linear, x_linear - PublishedTestProblems.c_scale(a, b) * c, 0.0),
        "adds to f": (x_linear, x_linear, c),
    }
    if a > 0.0:
        x_log = a * (b / a) ** 0.6
        comparisons["scales x"] = (x_log, x_log * math.exp(-c * math.log(b / a)), 0.0)
    followed = set()
    for name, (x, x_at_c_0, offset) in comparisons.items():
        try:
            is_followed = candidate.xc_fun(x, c) == candidate.xc_fun(x_at_c_0, 0.0) + offset
        except (ArithmeticError, ValueError):
            # outside a function's domain, Python's math raises where numba-compiled code returns NaN
            is_followed = False
        if is_followed:
            followed.add(name)
    return followed
