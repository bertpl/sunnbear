"""A validity result names the violated condition, and an enum of conditions holds 1 note per condition."""

import pytest

from sunnbear._core.problems.core import ParamConditionsEnum, ParamTupleValidity


class _ExampleParamConditions(ParamConditionsEnum):
    """`_ExampleParamConditions` holds 2 example conditions."""

    A_IS_POSITIVE = r"$\param{a} > 0$"
    B_IS_POSITIVE = r"$\param{b} > 0$"


def test_valid_result_is_true_and_names_no_condition():
    """The result for a valid tuple is True as a `bool`, without a violated condition."""
    # --- act --------------------------
    validity = ParamTupleValidity.new_valid()

    # --- assert -----------------------
    assert bool(validity) is True
    assert validity.violated_condition is None


def test_invalid_result_is_false_and_names_the_condition():
    """The result for an invalid tuple is False as a `bool`, and gives the condition with its note."""
    # --- act --------------------------
    validity = ParamTupleValidity.new_invalid(_ExampleParamConditions.B_IS_POSITIVE)

    # --- assert -----------------------
    assert bool(validity) is False
    assert validity.violated_condition is _ExampleParamConditions.B_IS_POSITIVE
    assert validity.violated_condition.note == r"$\param{b} > 0$"


def test_2_conditions_with_the_same_note_are_rejected():
    """An enum in which 2 conditions have the same note is rejected, because Python would merge them."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="B_IS_POSITIVE"):

        class DuplicateNoteParamConditions(ParamConditionsEnum):
            A_IS_POSITIVE = "the parameter is positive"
            B_IS_POSITIVE = "the parameter is positive"
