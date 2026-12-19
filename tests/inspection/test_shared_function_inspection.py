"""`SharedFunctionInspection` gives a shared function's presentation and the formulas whose math uses it."""

from sunnbear._core.inspection import FormulaInspection, SharedFunctionInspection
from sunnbear._core.problems.presentation import SharedFunctionPresentationRegistry
from tests.problems.helpers.example_formulas import ExampleCubic
from tests.problems.helpers.presentations import build_shared_function_presentation, define_presentation


def test_inspection_gives_the_presentation_and_the_formulas_that_use_it(isolated_formula_registry):
    """The inspection of every shared function includes a newly registered one, with the 1 formula that uses it, and the
    inspection of that formula gives the shared function and its note."""
    # --- arrange ----------------------
    presentation = build_shared_function_presentation(note="A note.")
    SharedFunctionPresentationRegistry.register_presentations(presentation)

    class DoubledCubic(ExampleCubic):
        """This formula gets the presentation that uses the shared function."""

        number = (99, 906)
        name = "Doubled cubic"
        jit = False

    define_presentation(DoubledCubic, expression=r"\doubled{\x} - \param{p1} \x - \c")

    # --- act --------------------------
    [inspection] = [
        inspection
        for inspection in SharedFunctionInspection.of_all_shared_functions()
        if inspection.presentation is presentation
    ]

    # --- assert -----------------------
    [formula] = inspection.formulas
    assert type(formula) is DoubledCubic
    assert FormulaInspection(formula).used_shared_function_presentations == (presentation,)
    assert FormulaInspection(formula).notes == ("A note.",)


def test_inspection_counts_the_formulas_that_use_the_function_through_another_one(isolated_formula_registry):
    """A formula that uses a shared function only through another one's definition is listed among the formulas of
    both shared functions, and gets the definitions and notes of both."""
    # --- arrange ----------------------
    doubled = build_shared_function_presentation(note="A note on doubling.")
    quadrupled = build_shared_function_presentation(
        name="Quadrupled", command=r"\quadrupled", definition=r"\doubled{\doubled{#1}}", note="A note on quadrupling."
    )
    SharedFunctionPresentationRegistry.register_presentations(doubled, quadrupled)

    class QuadrupledCubic(ExampleCubic):
        r"""This formula's presentation uses ``\quadrupled``, which is defined with ``\doubled``."""

        number = (99, 907)
        name = "Quadrupled cubic"
        jit = False

    define_presentation(QuadrupledCubic, expression=r"\quadrupled{\x} - \param{p1} \x - \c")

    # --- act --------------------------
    inspections_by_command = {
        inspection.presentation.command: inspection for inspection in SharedFunctionInspection.of_all_shared_functions()
    }

    # --- assert -----------------------
    [formula] = inspections_by_command[r"\doubled"].formulas
    assert type(formula) is QuadrupledCubic
    assert inspections_by_command[r"\quadrupled"].presentation.used_shared_function_presentations == (doubled,)
    assert FormulaInspection(formula).used_shared_function_presentations == (quadrupled, doubled)
    assert FormulaInspection(formula).notes == ("A note on quadrupling.", "A note on doubling.")
