"""The file of precomputed subsets has 1 line per subset, in a fixed order, and reading it returns these subsets."""

from sunnbear._core.problems.core import ParamAxis, ParamNotation, ParamRounding
from sunnbear._core.problems.core.params import (
    PrecomputedParamGridSubset,
    load_precomputed_param_grid_subsets,
    write_precomputed_param_grid_subsets,
)

_AXIS_OF_A = ParamAxis("a", 0.0, 9.0, 1.0)
_AXIS_OF_B = ParamAxis("b", 0.0, 3.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER)


def test_reading_the_file_returns_the_subsets_sorted_by_axes_and_number_of_tuples(tmp_path):
    """Reading the file returns the subsets that were written, sorted by the text of their axes, then by their number of
    tuples."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    small_subset_of_axis_a = PrecomputedParamGridSubset(axes=(_AXIS_OF_A,), tuple_indices=(0, 9))
    large_subset_of_axis_a = PrecomputedParamGridSubset(
        axes=(_AXIS_OF_A,), tuple_indices=(0, 1, 2, 3, 4, 5, 6, 7, 8, 9)
    )
    subset_of_axes_b_and_a = PrecomputedParamGridSubset(axes=(_AXIS_OF_B, _AXIS_OF_A), tuple_indices=(0, 9, 30, 59))

    # --- act --------------------------
    write_precomputed_param_grid_subsets(path, [subset_of_axes_b_and_a, large_subset_of_axis_a, small_subset_of_axis_a])

    # --- assert -----------------------
    assert load_precomputed_param_grid_subsets(path) == [
        small_subset_of_axis_a,
        large_subset_of_axis_a,
        subset_of_axes_b_and_a,
    ]


def test_the_file_has_1_line_per_subset(tmp_path):
    """Each subset is 1 line between the brackets of the list, so that a changed recipe is 1 changed line in a diff."""
    # --- arrange ----------------------
    path = tmp_path / "subsets.json"
    subsets = [
        PrecomputedParamGridSubset(axes=(_AXIS_OF_A,), tuple_indices=(0, 9)),
        PrecomputedParamGridSubset(axes=(_AXIS_OF_B,), tuple_indices=(0, 5)),
    ]

    # --- act --------------------------
    write_precomputed_param_grid_subsets(path, subsets)

    # --- assert -----------------------
    first_line, *subset_lines, last_line = path.read_text().splitlines()
    assert (first_line, last_line) == ("[", "]")
    assert len(subset_lines) == len(subsets)
