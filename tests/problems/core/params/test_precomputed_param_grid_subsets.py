"""The file of precomputed subsets has 1 line per subset, in a fixed order, and gives back what was written."""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRounding
from sunnbear._core.problems.core.params import (
    PrecomputedParamGridSubset,
    load_precomputed_param_grid_subsets,
    write_precomputed_param_grid_subsets,
)

_A_AXIS = ParamAxis("a", 0.0, 9.0, 1.0)
_B_AXIS = ParamAxis("b", 0.0, 3.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER)


def test_the_file_gives_back_the_subsets_sorted_by_axes_and_number_of_tuples(tmp_path):
    """The subsets are read back equal, sorted by the text of their axes, then by their number of tuples, whatever the
    order in which they were given."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    small_a_subset = PrecomputedParamGridSubset(axes=(_A_AXIS,), tuple_indices=(0, 9))
    large_a_subset = PrecomputedParamGridSubset(axes=(_A_AXIS,), tuple_indices=(0, 1, 2, 3, 4, 5, 6, 7, 8, 9))
    b_subset = PrecomputedParamGridSubset(axes=(_B_AXIS, _A_AXIS), tuple_indices=(0, 9, 30, 59))

    # --- act --------------------------
    write_precomputed_param_grid_subsets(path, [b_subset, large_a_subset, small_a_subset])

    # --- assert -----------------------
    assert load_precomputed_param_grid_subsets(path) == [small_a_subset, large_a_subset, b_subset]


def test_the_file_has_1_line_per_subset(tmp_path):
    """Each subset is 1 line between the brackets of the list, so that a changed recipe is 1 changed line in a diff."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    subsets = [
        PrecomputedParamGridSubset(axes=(_A_AXIS,), tuple_indices=(0, 9)),
        PrecomputedParamGridSubset(axes=(_B_AXIS,), tuple_indices=(0, 5)),
    ]

    # --- act --------------------------
    write_precomputed_param_grid_subsets(path, subsets)

    # --- assert -----------------------
    first_line, *subset_lines, last_line = path.read_text().splitlines()
    assert (first_line, last_line) == ("[", "]")
    assert len(subset_lines) == len(subsets)
