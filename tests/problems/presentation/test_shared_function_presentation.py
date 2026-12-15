"""A shared function's presentation checks its command and its LaTeX, and the registry finds it by its command."""

import pytest

from sunnbear._core.problems.presentation import SharedFunctionPresentationRegistry
from tests.problems.helpers.presentations import build_shared_function_presentation


# ==================================================================================================
#  SharedFunctionPresentation
# ==================================================================================================
def test_display_defines_the_function_with_the_symbols_of_its_arguments():
    """The display is an equation: the command with the arguments' symbols, and the definition with those symbols."""
    # --- arrange ----------------------
    presentation = build_shared_function_presentation(
        command=r"\scaled", argument_symbols=(r"\x", "s_{+}"), katex_macro="[#1]_{#2}", definition=r"#2 \, #1 + |#1|"
    )

    # --- act / assert -----------------
    assert presentation.display == r"\scaled{\x}{s_{+}} = s_{+} \, \x + |\x|"


def test_a_definition_may_leave_out_an_argument():
    """A definition in words names no argument."""
    # --- arrange / act ----------------
    presentation = build_shared_function_presentation(definition=r"\text{a fixed value}")

    # --- assert -----------------------
    assert presentation.display.endswith(r" = \text{a fixed value}")


@pytest.mark.parametrize(
    "declarations, message",
    [
        pytest.param({"command": "doubled"}, "not a backslash followed by letters", id="command_without_backslash"),
        pytest.param({"command": r"\doubled2"}, "not a backslash followed by letters", id="command_with_digit"),
        pytest.param({"katex_macro": "D"}, "must name each", id="macro_without_argument"),
        pytest.param({"katex_macro": "D(#1, #2)"}, "must name each", id="macro_with_surplus_argument"),
        pytest.param({"definition": "#1 + #2"}, "beyond the function's 1", id="definition_with_surplus_argument"),
    ],
)
def test_invalid_declarations_are_rejected(declarations, message):
    """A command that is no LaTeX command, and LaTeX that names other arguments than the function's, are rejected."""
    with pytest.raises(ValueError, match=message):
        build_shared_function_presentation(**declarations)


# ==================================================================================================
#  SharedFunctionPresentationRegistry
# ==================================================================================================
def test_the_registry_finds_a_presentation_by_its_command(isolated_formula_registry):
    """The registry returns a registered presentation for its command and lists it last, and None for other commands."""
    # --- arrange ----------------------
    presentation = build_shared_function_presentation(command=r"\doubled")

    # --- act --------------------------
    SharedFunctionPresentationRegistry.register_presentation(presentation)

    # --- assert -----------------------
    assert SharedFunctionPresentationRegistry.presentation_of(r"\doubled") is presentation
    assert SharedFunctionPresentationRegistry.presentation_of(r"\sin") is None
    assert SharedFunctionPresentationRegistry.presentations()[-1] is presentation


def test_a_command_stands_for_1_shared_function(isolated_formula_registry):
    """Registering a 2nd presentation with the same command is rejected, with the names of both functions."""
    # --- arrange ----------------------
    first, second = (build_shared_function_presentation(name=name) for name in ("First", "Second"))
    SharedFunctionPresentationRegistry.register_presentation(first)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="2 shared functions: 'First' and 'Second'"):
        SharedFunctionPresentationRegistry.register_presentation(second)
