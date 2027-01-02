"""A parameter recipe describes combinations of a formula's parameter values, as a grid or as a table.

A `ParamRecipe` numbers its combinations, so that each one can be looked up by its index, and comes in 2 kinds:

- **`ParamGrid`** sweeps a grid. A grid composes 3 small pieces, innermost first::

      ParamNotation  how one axis maps grid arguments to values
          │          (DECIMAL, or a power notation, whose grid arguments are exponents)
          │
      ParamAxis      one swept parameter: a named argument grid from `start` to
          │          `stop` in steps of `step`, materialized by values() through
          │          the axis's notation (a POW2 axis emits 2^g), and optionally
          │          rounded to integers (ParamRounding)
          │
      ParamGrid      1 or more axes, combined in 1 of these ways, 1 subclass
                     each:
                     - ParamProductGrid -> the axes' Cartesian product
                     - ParamCoupledGrid -> a coupled sweep, in which the axes
                       advance together at their own resolutions and their
                       lengths need not match

- **`ParamTable`** lists its combinations one by one, for parameter values that form no grid, such as a paper's
  published values.

A recipe only describes combinations, and a formula can reject some of them. A recipe can also have an `n_tuples`:
a formula then uses only an evenly spread subset of that many combinations.

`Formula.build_param_tuples` turns a recipe into parameter tuples: it takes the combinations of the subset, or every
combination if the recipe has no `n_tuples`, and drops the combinations that the formula rejects.

A formula holds a *tuple* of recipes and its candidates are their concatenation,
so recipes are additive: anything the small grammar above cannot express is
written as one more recipe, not as a richer axis. Every recipe's parameter
names must match the formula's declared `param_names`, which is what fixes the
meaning of tuple position (`Formula._validate_recipes`).
"""

import functools
import itertools
import math
from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any, ClassVar

from .param_axis import ParamAxis
from .param_values import CANONICAL_DIGITS, ParamNotation


# ==================================================================================================
#  ParamRecipe
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamRecipe(ABC):
    r"""`ParamRecipe` describes combinations of parameter values, and can ask for an evenly spread subset of them.

    Attributes:
        summary: A text for a reader that says which behavior the recipe covers, or what sets it apart from the
            formula's other recipes, such as "Very steep roots.". It may also say how the difficulty changes over the
            recipe, or why a range stops where it does.

            The text doesn't repeat ranges, steps or counts, because a consumer can show those from the axes.

            It is written in sunnbear's LaTeX notation (`sunnbear._core.problems.presentation`), with its math as
            ``$…$`` inline and ``$$…$$`` for display. The catalog's tests require a summary of every recipe of a
            shipped formula.
        n_tuples: The number of combinations in the evenly spread subset to use, or None to use every combination. The
            formula then drops the combinations that it rejects, so it can get fewer tuples than `n_tuples`.

            Only a `ParamProductGrid` can have a subset; for another recipe with an `n_tuples`,
            `Formula.build_param_tuples` raises a `ValueError`.
    """

    summary: str | None = None
    n_tuples: int | None = None

    # --------------------------------------------------------------------------
    #  Combinations
    # --------------------------------------------------------------------------
    @abstractmethod
    def param_names(self) -> tuple[str, ...]:
        """Return the names of the recipe's parameters, in tuple position order."""

    @property
    @abstractmethod
    def n_combinations(self) -> int:
        """Return the number of combinations, including those that a formula rejects or that lie outside the subset."""

    @abstractmethod
    def combination_at(self, index: int) -> tuple[float, ...]:
        """Return the combination at this index.

        Raises:
            IndexError: If `index` is negative or at least `n_combinations`.
        """

    def combinations(self) -> Iterator[tuple[float, ...]]:
        """Yield every combination in the order of its index.

        These include the combinations that a formula rejects, and those outside the subset of `n_tuples`.
        """
        for index in range(self.n_combinations):
            yield self.combination_at(index)

    @abstractmethod
    def definition_to_json_values(self) -> dict[str, Any]:
        """Return what determines the recipe's tuples: its kind, its axes or rows, and `n_tuples`, without its texts.

        Writing the result to JSON and reading it back gives an equal dictionary, so the result can be compared with a
        stored one.
        """

    # --------------------------------------------------------------------------
    #  Texts for a reader
    # --------------------------------------------------------------------------
    @property
    def subset_summary(self) -> str | None:
        """Return a sentence that describes the subset to a reader, or None without an `n_tuples`."""
        if self.n_tuples is None:
            return None
        else:
            return f"An evenly spread subset of {self.n_tuples} of the {self._combinations_phrase}."

    def texts_for_a_reader(self) -> tuple[str, ...]:
        """Return the recipe's texts for a reader: its summary and the sentence on its subset, if it has them."""
        return tuple(text for text in (self.summary, self.subset_summary) if text is not None)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @property
    def _combinations_phrase(self) -> str:
        """Return the number of combinations as a phrase for a reader, such as "40 combinations"."""
        return f"{self.n_combinations} combinations"

    def _check_combination_index(self, index: int) -> None:
        """Check that the recipe has a combination with this index.

        Raises:
            IndexError: If `index` is negative or at least `n_combinations`.
        """
        if not 0 <= index < self.n_combinations:
            raise IndexError(f"The recipe has {self.n_combinations} combinations, and none with the index {index}.")


# ==================================================================================================
#  ParamGrid
# ==================================================================================================
@dataclass(frozen=True)
class ParamGrid(ParamRecipe):
    """`ParamGrid` is the base class of a recipe that combines the values of its axes, 1 axis per parameter.

    Each subclass combines the axes in its own way; the module docstring lists the subclasses.
    """

    _kind_in_definition: ClassVar[str]

    axes: tuple[ParamAxis, ...]

    def param_names(self) -> tuple[str, ...]:
        """Return the axis names, in tuple position order."""
        return tuple(axis.param_name for axis in self.axes)

    def definition_to_json_values(self) -> dict[str, Any]:
        """Return the grid's kind, its `n_tuples` and its axes."""
        return {
            "kind": self._kind_in_definition,
            "n_tuples": self.n_tuples,
            "axes": [axis.to_json_values() for axis in self.axes],
        }

    def texts_for_a_reader(self) -> tuple[str, ...]:
        """Return the texts for a reader that every recipe has, then the label and the summary of each axis."""
        axis_texts = (text for axis in self.axes for text in (axis.values_label, axis.values_summary))
        return (*super().texts_for_a_reader(), *axis_texts)


# ==================================================================================================
#  ParamProductGrid
# ==================================================================================================
@dataclass(frozen=True)
class ParamProductGrid(ParamGrid):
    """`ParamProductGrid` combines its axes into their Cartesian product, the last axis varying fastest.

    With an `n_tuples`, only an evenly spread subset of the product is used, which the library max-div picks
    (`GridSubsetSelector`):

    - max-div puts the combinations as far apart as it can, on the scale of each axis, linear or logarithmic;
    - for the `d` axes with more than 1 value, the subset holds the `2^d` corners: every combination of these axes'
      first and last values;
    - on an axis of ``n`` values, each value between the ends is used in at least ``n_tuples // n`` combinations, unless
      `n_tuples` is too small to reach this minimum on all axes at once.

    An axis with 1 value keeps that value in every combination and takes no part in choosing the subset.

    The subsets of sunnbear's own formulas are precomputed, so they are the same on every platform. For any other
    subset, max-div runs when the formula builds its parameter tuples (`Formula.build_param_tuples`). That can take
    about half a minute, and the picked combinations can differ slightly between platforms.

    Attributes:
        n_tuples: The number of combinations in the subset, or None for the whole product. It is at least the number of
            corners, `2^d`, and at most the number of combinations.

            An axis of ``n > 1`` values can have all of them in the subset only if `n_tuples` is at least
            ``n + 2^d - 2``; with a smaller subset, some values stay unused.
    """

    _kind_in_definition: ClassVar[str] = "product_grid"

    def __post_init__(self) -> None:
        """Check that `n_tuples`, if it is given, lies between the number of corners and the number of combinations.

        Raises:
            ValueError: If `n_tuples` lies outside these limits.
        """
        if self.n_tuples is not None:
            axis_lengths = tuple(len(values) for values in self._values_per_axis)
            min_tuples = 2 ** sum(n_values > 1 for n_values in axis_lengths)
            if not min_tuples <= self.n_tuples <= self.n_combinations:
                raise ValueError(
                    f"A subset of a ParamProductGrid of axes of lengths {axis_lengths} takes between {min_tuples} and "
                    f"{self.n_combinations} tuples (got n_tuples={self.n_tuples})."
                )

    @property
    def n_combinations(self) -> int:
        """Return the product of the axes' numbers of values."""
        return math.prod(len(values) for values in self._values_per_axis)

    def combination_at(self, index: int) -> tuple[float, ...]:
        """Return the combination at this index in the axes' Cartesian product, without listing the others.

        Raises:
            IndexError: If `index` is negative or at least `n_combinations`.
        """
        self._check_combination_index(index)
        remaining_index = index
        reversed_combination = []
        for values in reversed(self._values_per_axis):
            remaining_index, index_on_axis = divmod(remaining_index, len(values))
            reversed_combination.append(values[index_on_axis])
        return tuple(reversed(reversed_combination))

    def tuple_index(self, index_per_axis: tuple[int, ...]) -> int:
        """Return the index of a combination, given the index of its value on each axis."""
        tuple_index = 0
        for index, values in zip(index_per_axis, self._values_per_axis, strict=True):
            tuple_index = tuple_index * len(values) + index
        return tuple_index

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @property
    def _combinations_phrase(self) -> str:
        r"""Return the shape of the axes' product as a phrase for a reader.

        An example is "$100 \times 125$ combinations of the parameters' values".
        """
        shape = r" \times ".join(str(len(values)) for values in self._values_per_axis)
        return f"${shape}$ combinations of the parameters' values"

    @functools.cached_property
    def _values_per_axis(self) -> tuple[tuple[float, ...], ...]:
        """Return the values of each axis. They are cached, because `combination_at` needs them for every index."""
        return tuple(axis.values() for axis in self.axes)


# ==================================================================================================
#  ParamCoupledGrid
# ==================================================================================================
@dataclass(frozen=True)
class ParamCoupledGrid(ParamGrid):
    """`ParamCoupledGrid` combines its axes into a coupled sweep, in which they advance together.

    The axes advance together as 1 shared position moves through ``[0, 1]``, each at its own resolution, so their
    lengths need not match, and the sweep has about as many combinations as the sum of the axes' lengths.
    """

    _kind_in_definition: ClassVar[str] = "coupled_grid"

    @property
    def n_combinations(self) -> int:
        """Return the number of combinations of the sweep."""
        return len(self._sweep)

    def combination_at(self, index: int) -> tuple[float, ...]:
        """Return the combination at this index in the order of the sweep.

        Raises:
            IndexError: If `index` is negative or at least `n_combinations`.
        """
        self._check_combination_index(index)
        return self._sweep[index]

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @functools.cached_property
    def _sweep(self) -> tuple[tuple[float, ...], ...]:
        """Return the combinations of the sweep, which advances every axis along one shared position in ``[0, 1]``.

        The combinations are cached, because every call of `combination_at` would otherwise walk the whole sweep again.

        Each axis divides ``[0, 1]`` into the position ranges of its values (`ParamAxis.value_position_ranges`). The
        sweep walks the *union* of all axes' boundaries from 0 to 1, appending a combination of every axis's current
        value after each crossing.

        The 5-point axis p1 (boundaries 1/8, 3/8, 5/8, 7/8) and the 3-point axis p2 (boundaries 1/4, 3/4) of
        `ParamAxis.value_position_ranges` line up like this::

            shared position:  0 --+--+--+--+--+--+-- 1
                                 1/8 | 3/8 5/8 | 7/8
                                    1/4       3/4

            appended: (0,0) (1,0) (1,1) (2,1) (3,1) (3,2) (4,2)

        Two properties follow, and they are the whole point: each axis steps at
        its own resolution, and no axis ever loses a value — so axis lengths
        need neither match nor be reconciled, where a fixed-count sample of the
        shared position would silently skip values of the finer axis.

        Usually one coordinate steps at a time; axes whose boundaries coincide
        step together (any 2 unrounded even-length axes share the boundary
        ``1/2``). Unrounded axes of equal length reduce to a plain zip, and
        axes that each hold a single value give exactly one combination.

        An axis has a boundary only where its value changes, so the sweep
        never holds the same combination twice in a row.

        The implementation is a merge walk: instead of sampling positions and
        locating each axis within them, the boundaries become a sorted event
        stream, and each event advances the axes it belongs to. The boundaries
        are exact fractions, so ordering and coincidence need no tolerance.

        The sweep assumes every axis holds at least one value range, which
        `ParamAxis.value_position_ranges` guarantees.
        """
        per_axis = [axis.value_position_ranges() for axis in self.axes]
        events = sorted(
            (value_position_range.position_stop, axis)
            for axis, ranges in enumerate(per_axis)
            for value_position_range in ranges[:-1]
        )
        indices = [0] * len(per_axis)
        combinations = [tuple(ranges[0].value for ranges in per_axis)]
        for _, coinciding in itertools.groupby(events, key=lambda event: event[0]):
            for _, axis in coinciding:
                indices[axis] += 1
            combinations.append(tuple(ranges[index].value for ranges, index in zip(per_axis, indices, strict=True)))
        return tuple(combinations)


# ==================================================================================================
#  ParamTable
# ==================================================================================================
@dataclass(frozen=True)
class ParamTable(ParamRecipe):
    """`ParamTable` lists combinations of parameter values one by one.

    A table holds values that form no grid, such as a paper's published values (``n = 1, 5, 15, 20``), or
    the combinations of several parameters that the paper gives, where the product of the parameters' values would
    add combinations that the paper does not give.

    Attributes:
        names: The names of the parameters, in tuple position order.
        rows: The combinations, each with 1 value per name. Every value must be a valid parameter value
            (`ParamNotation.is_valid_value`), so that each candidate's `ProblemId` can spell its parameter values.
    """

    names: tuple[str, ...]
    rows: tuple[tuple[float, ...], ...]

    def __post_init__(self) -> None:
        """Check that the table has rows, that each row has 1 value per name, and that every value is valid.

        Raises:
            ValueError: If the table has no rows, a row's length differs from the number of names, or a value is
                not a valid parameter value.
        """
        if not self.rows:
            raise ValueError("A ParamTable needs at least 1 row.")
        for row in self.rows:
            if len(row) != len(self.names):
                raise ValueError(f"ParamTable row {row} does not have 1 value for each of the names {self.names}.")
            for value in row:
                if not ParamNotation.is_valid_value(value):
                    raise ValueError(
                        f"ParamTable value {value!r} is not a valid parameter value: no notation spells it with "
                        f"{CANONICAL_DIGITS} significant digits or fewer."
                    )

    def param_names(self) -> tuple[str, ...]:
        """Return the names of the table's parameters, in tuple position order."""
        return self.names

    @property
    def n_combinations(self) -> int:
        """Return the number of rows."""
        return len(self.rows)

    def combination_at(self, index: int) -> tuple[float, ...]:
        """Return the row at this index, with each value as a float.

        Raises:
            IndexError: If `index` is negative or at least `n_combinations`.
        """
        self._check_combination_index(index)
        return tuple(float(value) for value in self.rows[index])

    def definition_to_json_values(self) -> dict[str, Any]:
        """Return the table's kind, its `n_tuples`, the names of its parameters and its rows."""
        return {
            "kind": "table",
            "n_tuples": self.n_tuples,
            "param_names": list(self.names),
            "rows": [list(row) for row in self.rows],
        }
