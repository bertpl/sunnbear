"""This module holds the precomputed tuples of a `ParamSubsetGrid`, and reads and writes the file that stores them.

Precomputed tuples are those that max-div picked once, on 1 machine. Every installation of sunnbear then has the same
tuples. The tuples that max-div picks can differ slightly between platforms, and between versions of max-div and numba.

The file is a JSON list with 1 line per subset, so that a changed recipe is 1 changed line in a diff. The lines are
sorted, so that their order doesn't depend on the order of the recipes.
"""

import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Self

from .param_axis import ParamAxis
from .param_grid_subset_spec import ParamGridSubsetSpec


# ==================================================================================================
#  PrecomputedParamGridSubset
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class PrecomputedParamGridSubset:
    """`PrecomputedParamGridSubset` holds the tuples that max-div picked from 1 grid.

    Attributes:
        axes: The axes of the grid.
        tuple_indices: The picked tuples, as ascending indices into the tuples of the full grid,
            ``ParamProductGrid(axes=axes).tuples()``.
    """

    axes: tuple[ParamAxis, ...]
    tuple_indices: tuple[int, ...]

    @property
    def subset_spec(self) -> ParamGridSubsetSpec:
        """Return the spec of this subset: its axes, and the number of its tuples."""
        return ParamGridSubsetSpec(axes=self.axes, n_tuples=len(self.tuple_indices))

    def to_json_values(self) -> dict[str, Any]:
        """Return the subset as JSON values, 1 key per attribute."""
        return {"axes": [axis.to_json_values() for axis in self.axes], "tuple_indices": list(self.tuple_indices)}

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_json_values(cls, json_values: dict[str, Any]) -> Self:
        """Return the subset rebuilt from the JSON values of `to_json_values`."""
        return cls(
            axes=tuple(ParamAxis.from_json_values(axis) for axis in json_values["axes"]),
            tuple_indices=tuple(json_values["tuple_indices"]),
        )


# ==================================================================================================
#  The file
# ==================================================================================================
def load_precomputed_param_grid_subsets(path: Path) -> list[PrecomputedParamGridSubset]:
    """Return the subsets of the file."""
    return [PrecomputedParamGridSubset.from_json_values(json_values) for json_values in json.loads(path.read_text())]


def write_precomputed_param_grid_subsets(path: Path, subsets: Iterable[PrecomputedParamGridSubset]) -> None:
    """Write the file, which then holds only these subsets."""
    all_json_values = sorted(
        (subset.to_json_values() for subset in subsets),
        key=lambda json_values: (json.dumps(json_values["axes"]), len(json_values["tuple_indices"])),
    )
    lines = ",\n".join(json.dumps(json_values) for json_values in all_json_values)
    path.write_text(f"[\n{lines}\n]\n")
