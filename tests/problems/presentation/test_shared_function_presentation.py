"""A shared function's presentation checks its command and its LaTeX, and the registry finds it by its command."""

import pytest

from sunnbear._core.problems.presentation import SharedFunctionGroup, SharedFunctionPresentationRegistry
from tests.problems.helpers.presentations import build_shared_function_presentation


# ==================================================================================================
#  SharedFunctionPresentation
# ==================================================================================================
@pytest.mark.parametrize(
    "declarations, expected",
    [
        pytest.param(
            {
                "command": r"\scaled",
                "argument_symbols": (r"\x", "s_{+}"),
                "katex_macro": "[#1]_{#2}",
                "definition": r"#2 \, #1 + |#1|",
            },
            r"\scaled{\x}{s_{+}} = s_{+} \, \x + |\x|",
            id="each_argument",
        ),
        pytest.param(
            {"definition": r"\text{a fixed value}"}, r"\doubled{\x} = \text{a fixed value}", id="definition_in_words"
        ),
    ],
)
def test_display_defines_the_function_with_the_symbols_of_its_arguments(declarations, expected):
    """The display is an equation: the command with the arguments' symbols, and the definition with those symbols."""
    assert build_shared_function_presentation(**declarations).display == expected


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
    """A command that is not a backslash followed by letters is rejected, and so is a KaTeX macro or a definition whose
    arguments do not match the function's."""
    with pytest.raises(ValueError, match=message):
        build_shared_function_presentation(**declarations)


# ==================================================================================================
#  SharedFunctionPresentationRegistry
# ==================================================================================================
def test_the_registry_finds_a_presentation_by_its_command(isolated_formula_registry):
    """The registry returns a registered presentation for its command, and None for other commands."""
    # --- arrange ----------------------
    presentation = build_shared_function_presentation(command=r"\doubled")

    # --- act --------------------------
    SharedFunctionPresentationRegistry.register_presentation(presentation)

    # --- assert -----------------------
    assert SharedFunctionPresentationRegistry.presentation_of(r"\doubled") is presentation
    assert SharedFunctionPresentationRegistry.presentation_of(r"\sin") is None


def test_the_registry_lists_the_presentations_group_by_group(isolated_formula_registry):
    """The registry lists the presentations in the order of the groups, and within a group in the order of their
    registration."""
    # --- arrange ----------------------
    last_group, first_group = (
        SharedFunctionGroup.PROBABILITY_DISTRIBUTIONS,
        SharedFunctionGroup.SIGN_DEPENDENT_POWERS_AND_SLOPES,
    )
    in_last_group = build_shared_function_presentation(name="In last group", command=r"\inlastgroup", group=last_group)
    first_in_first_group, second_in_first_group = (
        build_shared_function_presentation(name=name, command=command, group=first_group)
        for name, command in (
            ("First in first group", r"\firstinfirstgroup"),
            ("Second in first group", r"\secondinfirstgroup"),
        )
    )

    # --- act --------------------------
    for presentation in (in_last_group, first_in_first_group, second_in_first_group):
        SharedFunctionPresentationRegistry.register_presentation(presentation)
    presentations = SharedFunctionPresentationRegistry.presentations()

    # --- assert -----------------------
    group_order = list(SharedFunctionGroup)
    assert [group_order.index(presentation.group) for presentation in presentations] == sorted(
        group_order.index(presentation.group) for presentation in presentations
    )
    assert presentations.index(first_in_first_group) < presentations.index(second_in_first_group)
    assert presentations[-1] is in_last_group


def test_a_command_stands_for_1_shared_function(isolated_formula_registry):
    """Registering a 2nd presentation with the same command is rejected, with the names of both functions."""
    # --- arrange ----------------------
    first, second = (build_shared_function_presentation(name=name) for name in ("First", "Second"))
    SharedFunctionPresentationRegistry.register_presentation(first)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="2 shared functions: 'First' and 'Second'"):
        SharedFunctionPresentationRegistry.register_presentation(second)
