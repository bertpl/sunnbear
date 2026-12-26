"""`root_location_note` says where a formula's root lies, and which point of the original curve it is."""

import pytest

from sunnbear._core.problems.catalog.presentation_notes import root_location_note


@pytest.mark.parametrize(
    "root_latex, expected_root, expected_root_at_c_0",
    [
        pytest.param(r"\param{r}", r"$\x = \param{r} + \c$", r"$\x = \param{r}$", id="symbol"),
        pytest.param(r"1 - \param{d}", r"$\x = 1 - \param{d} + \c$", r"$\x = 1 - \param{d}$", id="expression"),
    ],
)
def test_root_location_note_gives_the_root_and_its_point_of_the_original_curve(
    root_latex, expected_root, expected_root_at_c_0
):
    """The note gives the root's location at any ``c`` first, and then its location at ``c = 0``."""
    # --- act --------------------------
    note = root_location_note(root_latex)

    # --- assert -----------------------
    assert note.index(expected_root) < note.index(expected_root_at_c_0)
