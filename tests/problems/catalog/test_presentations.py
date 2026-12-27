"""Each shipped formula and category declares what a reader sees of it, and each formula applies ``c`` as it declares.

The checks of a presentation's own notation, placeholders and definitions run when its class is defined
(`FormulaPresentation`); these tests add the requirements that apply only to the shipped formulas and categories.

The tests of the package `c01_published_test_problems` check category 1's rule for the size of the shift;
`test_formula_moves_its_curve_by_its_declared_shifts` checks the declared shifts of category 1's formulas as well.
"""

import importlib
import inspect
import pkgutil

import numpy as np
import pytest

import sunnbear._core.problems.catalog as catalog
from sunnbear._core.problems.catalog import shared_function_presentations
from sunnbear._core.problems.core import CandidateTestProblem, Formula, FormulaRegistry
from sunnbear._core.problems.presentation import (
    FormulaPresentationRegistry,
    LatexTemplate,
    OtherEffectOfC,
    SharedFunctionGroup,
    SharedFunctionPresentation,
    SharedFunctionPresentationRegistry,
    ShiftsSinePhase,
    ShiftsXOrY,
)
from tests.problems.helpers.curve_shifts_check import follows_curve_shifts
from tests.problems.helpers.effect_of_c_check import follows_effect_of_c
from tests.problems.helpers.piecewise_constant_formulas import PIECEWISE_CONSTANT_FORMULA_NUMBERS
from tests.problems.helpers.presentations import presentation_of_shipped_formula
from tests.problems.helpers.rough_formulas import ROUGH_FORMULA_NUMBERS

_CATALOG_PREFIX = f"{catalog.__name__}."
_SHIPPED_FORMULAS = [
    formula for formula in FormulaRegistry.formulas() if type(formula).__module__.startswith(_CATALOG_PREFIX)
]
_SHIPPED_CATEGORIES = [
    category for category in FormulaRegistry.categories() if type(category).__module__.startswith(_CATALOG_PREFIX)
]
# A formula counts as piecewise constant when its candidate with the narrowest interval takes at most this many values
# at c = 0.
#
# The values are counted at _N_X_VALUES_PER_GRID_TO_DETECT_PIECEWISE_CONSTANT_FORMULA x-values spread evenly over the
# interval, and at as many x-values that lie ever closer to its lower bound, because on an interval that starts next to
# a pole, a function may be nearly constant everywhere except extremely close to that bound.
_MAX_DISTINCT_VALUES_OF_PIECEWISE_CONSTANT_FORMULA = 8
_N_X_VALUES_PER_GRID_TO_DETECT_PIECEWISE_CONSTANT_FORMULA = 1001


def _first_middle_and_last_candidates(formula: Formula) -> tuple[CandidateTestProblem, ...]:
    """Return a formula's first, middle and last candidates, at which the tests of how it applies ``c`` evaluate it."""
    candidates = formula.build_all_candidates()
    return (candidates[0], candidates[len(candidates) // 2], candidates[-1])


# _FORMULAS_WITH_CURVE_SHIFTS holds the formulas whose effect_of_c gives the shifts of their curve: those that declare
# ShiftsXOrY
_FORMULAS_WITH_CURVE_SHIFTS = [
    formula
    for formula in _SHIPPED_FORMULAS
    if isinstance(presentation_of_shipped_formula(formula).effect_of_c, ShiftsXOrY)
]
# _FORMULAS_TO_CHECK_FOR_C holds the formulas whose way of applying c is checked by follows_effect_of_c; a formula that
# declares the shifts of its curve gets the stricter check of follows_curve_shifts instead, and only the formula's own
# test cases check a ShiftsSinePhase or an OtherEffectOfC
_FORMULAS_TO_CHECK_FOR_C = [
    formula
    for formula in _SHIPPED_FORMULAS
    if formula.number[0] != 1
    and formula.number not in PIECEWISE_CONSTANT_FORMULA_NUMBERS
    and formula.number not in ROUGH_FORMULA_NUMBERS
    and formula not in _FORMULAS_WITH_CURVE_SHIFTS
    and not isinstance(presentation_of_shipped_formula(formula).effect_of_c, (ShiftsSinePhase, OtherEffectOfC))
]
_ROUGH_FORMULAS = [formula for formula in _SHIPPED_FORMULAS if formula.number in ROUGH_FORMULA_NUMBERS]


# ==================================================================================================
#  Texts for a reader
# ==================================================================================================
# Each test of this section and the next checks every shipped formula or category in 1 test, and lists the ones that
# fail; the checks are cheap, so 1 test item per formula or category would only add items.
def test_formula_texts_hold_no_code():
    """A text for a reader names no class or constant of sunnbear's code, so it holds no code span in backticks."""
    # --- act --------------------------
    failing = []
    for formula in _SHIPPED_FORMULAS:
        recipe_texts = [text for recipe in formula.recipes() for text in recipe.texts_for_a_reader()]
        texts = (*presentation_of_shipped_formula(formula).texts_for_a_reader(), *recipe_texts)
        if any("`" in text for text in texts):
            failing.append(formula.label)

    # --- assert -----------------------
    assert failing == []


def test_category_descriptions_hold_no_code():
    """A category's description names no class or constant of sunnbear's code, so it holds no code span."""
    # --- act --------------------------
    failing = [
        category.label
        for category in _SHIPPED_CATEGORIES
        if category.description is not None and "`" in category.description
    ]

    # --- assert -----------------------
    assert failing == []


def test_recipe_summaries_name_only_parameters():
    """A recipe's summary names only parameters of its formula, and renders with their symbols."""
    # --- act --------------------------
    failing = []
    for formula in _SHIPPED_FORMULAS:
        for recipe in formula.recipes():
            if recipe.summary is not None:
                try:
                    presentation_of_shipped_formula(formula).render_text_with_symbols(recipe.summary)
                except ValueError as error:
                    failing.append(f"{formula.label}: {error}")

    # --- assert -----------------------
    assert failing == []


# ==================================================================================================
#  Required declarations
# ==================================================================================================
def test_formulas_declare_what_a_reader_sees():
    """A shipped formula has a presentation, and each of its recipes has a summary."""
    # --- act --------------------------
    failing = []
    for formula in _SHIPPED_FORMULAS:
        has_presentation = FormulaPresentationRegistry.presentation_of(formula) is not None
        has_recipe_summaries = all(recipe.summary is not None for recipe in formula.recipes())
        if not has_presentation or not has_recipe_summaries:
            failing.append(formula.label)

    # --- assert -----------------------
    assert failing == []


def test_formulas_declare_parameter_conditions_exactly_where_they_check_parameters():
    """A shipped formula's presentation declares parameter conditions exactly when it overrides `is_param_tuple_valid`.

    The test does not compare a condition's text with the code that checks it, because the text is prose for a reader.
    """
    # --- act --------------------------
    failing = []
    for formula in _SHIPPED_FORMULAS:
        has_param_check = type(formula).is_param_tuple_valid is not Formula.is_param_tuple_valid
        has_param_conditions = len(presentation_of_shipped_formula(formula).param_conditions) > 0
        if has_param_check != has_param_conditions:
            failing.append(formula.label)

    # --- assert -----------------------
    assert failing == []


def test_categories_declare_their_descriptions():
    """A shipped category declares its description for a reader."""
    # --- act --------------------------
    failing = [category.label for category in _SHIPPED_CATEGORIES if category.description is None]

    # --- assert -----------------------
    assert failing == []


def test_names_and_symbols_a_and_b_are_the_interval_bounds():
    """A parameter with the name or symbol ``a`` or ``b`` has both, and is its formula's lower or upper interval bound.

    The symbols a and b then mean the interval's bounds in every formula that shows them.
    """
    # --- act --------------------------
    bound_index = {"a": 0, "b": 1}
    failing = []
    for formula in _SHIPPED_FORMULAS:
        for i_param, param in enumerate(presentation_of_shipped_formula(formula).param_presentations):
            if param.name in bound_index or param.latex_symbol in bound_index:
                is_bound = param.name == param.latex_symbol and all(
                    formula.interval_bounds(*param_values)[bound_index[param.name]] == param_values[i_param]
                    for recipe in formula.recipes()
                    for param_values in recipe.tuples()
                )
                if not is_bound:
                    failing.append(f"{formula.label}: {param.name}")

    # --- assert -----------------------
    assert failing == []


def test_definitions_come_after_a_line_that_uses_them():
    """Where a reader sees a formula's math, each definition comes after the expression or a definition that uses it.

    The test skips the definitions of the shared functions, which form a group of their own, and a definition that
    neither the expression nor another definition uses, because only a text such as a note uses it.
    """
    # --- act --------------------------
    failing = []
    for formula in _SHIPPED_FORMULAS:
        presentation = presentation_of_shipped_formula(formula)
        definitions = [
            definition
            for definition in presentation.definitions_in_display_order
            if definition.shared_function_presentation is None
        ]
        names = [LatexTemplate(definition.left_side).temporary_variables_and_functions[0] for definition in definitions]
        lines = [presentation.expression, *(definition.right_side for definition in definitions)]
        names_used_per_line = [LatexTemplate(line).temporary_variables_and_functions for line in lines]
        for i, name in enumerate(names):
            # line i + 1 defines the name, so the lines up to line i come before its definition
            is_used = any(name in used_names for used_names in names_used_per_line)
            is_used_before = any(name in used_names for used_names in names_used_per_line[: i + 1])
            if is_used and not is_used_before:
                failing.append(f"{formula.label}: {name[1]}")

    # --- assert -----------------------
    assert failing == []


# ==================================================================================================
#  Shared functions
# ==================================================================================================
def _declared_shared_function_presentations_with_module_names() -> list[tuple[str, SharedFunctionPresentation]]:
    """Return each `SharedFunctionPresentation` that a module of `shared_function_presentations` declares, with the
    module's name."""
    modules = [
        importlib.import_module(module_info.name)
        for module_info in pkgutil.walk_packages(
            shared_function_presentations.__path__, prefix=f"{shared_function_presentations.__name__}."
        )
        if not module_info.ispkg
    ]
    return [
        (module.__name__, value)
        for module in modules
        for value in vars(module).values()
        if isinstance(value, SharedFunctionPresentation)
    ]


def test_every_declared_shared_function_is_registered():
    """Each `SharedFunctionPresentation` that a module of `shared_function_presentations` declares is registered."""
    # --- act --------------------------
    declared_commands = {
        presentation.command for _, presentation in _declared_shared_function_presentations_with_module_names()
    }

    # --- assert -----------------------
    assert declared_commands
    assert declared_commands == {
        presentation.command for presentation in SharedFunctionPresentationRegistry.presentations()
    }


def test_each_shared_function_is_declared_in_the_subpackage_of_its_group():
    """A shared function's presentation is declared in the subpackage named after the function's group."""
    # --- act --------------------------
    misplaced = [
        (module_name, presentation.name)
        for module_name, presentation in _declared_shared_function_presentations_with_module_names()
        if module_name.split(".")[-2] != presentation.group.name.lower()
    ]

    # --- assert -----------------------
    assert misplaced == []


def test_every_group_holds_a_shared_function():
    """Each `SharedFunctionGroup` holds at least 1 shared function, because a reader would see an empty group."""
    # --- act --------------------------
    groups_in_use = {presentation.group for presentation in SharedFunctionPresentationRegistry.presentations()}

    # --- assert -----------------------
    assert groups_in_use == set(SharedFunctionGroup)


def test_a_shared_functions_code_calls_the_shared_functions_that_its_definition_writes():
    """The code of a shared function calls exactly the other shared functions whose commands its definition writes."""
    # --- act --------------------------
    violations = []
    for presentation in SharedFunctionPresentationRegistry.presentations():
        # with numba's JIT, the function is a dispatcher that keeps the Python function as `py_func`
        called_names = getattr(presentation.function, "py_func", presentation.function).__code__.co_names
        called = {
            other.command
            for other in SharedFunctionPresentationRegistry.presentations()
            if other is not presentation and other.function.__name__ in called_names
        }
        written = {
            command
            for command, _ in LatexTemplate(presentation.definition).commands_with_argument_counts
            if SharedFunctionPresentationRegistry.presentation_of(command) is not None
        }
        if called != written:
            violations.append((presentation.name, sorted(called), sorted(written)))

    # --- assert -----------------------
    assert violations == []


def test_formulas_show_each_shared_function_that_their_code_calls():
    """A formula whose code calls a shared function also shows that function's command."""
    # --- act --------------------------
    violations = []
    for formula in _SHIPPED_FORMULAS:
        called_names = type(formula).parametrized_fun.__code__.co_names
        shown_functions = presentation_of_shipped_formula(formula).used_shared_function_presentations
        for presentation in SharedFunctionPresentationRegistry.presentations():
            if presentation.function.__name__ in called_names and presentation not in shown_functions:
                violations.append((formula.label, presentation.command))

    # --- assert -----------------------
    assert violations == []


@pytest.mark.parametrize(
    "shared_function_presentation",
    SharedFunctionPresentationRegistry.presentations(),
    ids=lambda presentation: presentation.name,
)
def test_shared_function_has_the_arguments_of_its_code_and_several_formulas(shared_function_presentation):
    """A shared function's command takes as many arguments as its code, and at least 2 formulas use it."""
    # --- act --------------------------
    parameters = inspect.signature(shared_function_presentation.function).parameters
    formulas = [
        formula
        for formula in _SHIPPED_FORMULAS
        if shared_function_presentation in presentation_of_shipped_formula(formula).used_shared_function_presentations
    ]

    # --- assert -----------------------
    assert len(shared_function_presentation.argument_symbols) == len(parameters)
    assert len(formulas) >= 2


# ==================================================================================================
#  How c applies
# ==================================================================================================
@pytest.mark.parametrize(
    "formula", _FORMULAS_TO_CHECK_FOR_C, ids=[formula.label for formula in _FORMULAS_TO_CHECK_FOR_C]
)
def test_formula_applies_c_as_declared(formula):
    """Evaluated at its first, middle and last candidate, a formula applies ``c`` as its presentation's `effect_of_c`
    says.

    `follows_effect_of_c` cannot judge every candidate, such as one whose function is flat almost everywhere, so it
    must judge at least 1, and each candidate that it judges must follow the declared way.

    A formula whose presentation declares a `ShiftsSinePhase` or an `OtherEffectOfC` is not checked here: neither
    declaration states a change of the function's values that `follows_effect_of_c` could compare with its values at
    ``c = 0``.
    """
    # --- act --------------------------
    results = [
        follows_effect_of_c(candidate, presentation_of_shipped_formula(formula).effect_of_c)
        for candidate in _first_middle_and_last_candidates(formula)
    ]

    # --- assert -----------------------
    judged = [result for result in results if result is not None]
    assert judged
    assert all(judged)


@pytest.mark.parametrize(
    "formula", _FORMULAS_WITH_CURVE_SHIFTS, ids=[formula.label for formula in _FORMULAS_WITH_CURVE_SHIFTS]
)
def test_formula_moves_its_curve_by_its_declared_shifts(formula):
    """Evaluated at its first, middle and last candidate, a formula's curve moves by the shifts that its `effect_of_c`
    gives, at several values of ``c`` and at x-values across the interval."""
    # --- arrange ----------------------
    presentation = presentation_of_shipped_formula(formula)

    # --- act --------------------------
    results = []
    for candidate in _first_middle_and_last_candidates(formula):
        shifts = presentation.compute_curve_shifts_per_unit_of_c(candidate.id.param_values)
        results.append(follows_curve_shifts(candidate, shifts))

    # --- assert -----------------------
    judged = [result for result in results if result is not None]
    assert judged
    assert all(judged)


@pytest.mark.parametrize("formula", _ROUGH_FORMULAS, ids=[formula.label for formula in _ROUGH_FORMULAS])
def test_the_check_of_c_does_not_confirm_a_rough_formula(formula):
    """`follows_effect_of_c` does not confirm a rough formula: it rejects at least 1 of the formula's first, middle and
    last candidates, or can judge none of them, so that `ROUGH_FORMULA_NUMBERS` holds no formula that
    `test_formula_applies_c_as_declared` could check."""
    # --- act --------------------------
    results = [
        follows_effect_of_c(candidate, presentation_of_shipped_formula(formula).effect_of_c)
        for candidate in _first_middle_and_last_candidates(formula)
    ]

    # --- assert -----------------------
    judged = [result for result in results if result is not None]
    assert not judged or not all(judged)


def test_every_rough_formula_is_shipped():
    """`ROUGH_FORMULA_NUMBERS` names only shipped formulas, so that
    `test_the_check_of_c_does_not_confirm_a_rough_formula` covers each of them."""
    # --- act / assert -----------------
    assert {formula.number for formula in _ROUGH_FORMULAS} == ROUGH_FORMULA_NUMBERS


def test_the_piecewise_constant_formulas_are_those_that_take_few_values_on_their_narrowest_interval():
    """`PIECEWISE_CONSTANT_FORMULA_NUMBERS` holds exactly the formulas outside category 1 whose candidate with the
    narrowest interval takes at most `_MAX_DISTINCT_VALUES_OF_PIECEWISE_CONSTANT_FORMULA` values at c = 0, so that
    `test_formula_applies_c_as_declared` skips no other formula.

    On an extremely wide interval, the formula of a signal-processing window, which is constant beyond the window's end,
    would take few values as well, because nearly every x-value lies beyond that end.
    """
    # --- act --------------------------
    piecewise_constant_formula_numbers = set()
    for formula in _SHIPPED_FORMULAS:
        if formula.number[0] != 1:
            candidate = min(formula.build_all_candidates(), key=lambda candidate: candidate.b - candidate.a)
            n_x_values_per_grid = _N_X_VALUES_PER_GRID_TO_DETECT_PIECEWISE_CONSTANT_FORMULA
            evenly_spread_x_values = np.linspace(candidate.a, candidate.b, n_x_values_per_grid)
            relative_distances_to_lower_bound = np.geomspace(1e-20, 1.0, n_x_values_per_grid, endpoint=False)
            x_values_near_lower_bound = candidate.a + relative_distances_to_lower_bound * (candidate.b - candidate.a)
            x_values = [*evenly_spread_x_values, *x_values_near_lower_bound]
            distinct_values = set()
            for x in x_values:
                distinct_values.add(candidate.xc_fun(float(x), 0.0))
                if len(distinct_values) > _MAX_DISTINCT_VALUES_OF_PIECEWISE_CONSTANT_FORMULA:
                    break
            else:
                piecewise_constant_formula_numbers.add(formula.number)

    # --- assert -----------------------
    assert piecewise_constant_formula_numbers == PIECEWISE_CONSTANT_FORMULA_NUMBERS
