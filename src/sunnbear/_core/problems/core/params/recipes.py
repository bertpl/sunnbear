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

A recipe only describes combinations, and a formula can reject some of them; the others are the recipe's valid
combinations. A recipe can also have an `n_tuples`: the formula then keeps only an evenly spread subset of that many
valid combinations.

So `Formula.build_param_tuples` gives the recipe's parameter tuples: all its valid combinations or, with an `n_tuples`,
the evenly spread subset of them.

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
    r"""`ParamRecipe` describes combinations of parameter values, and how many of the valid ones to keep.

    Attributes:
        summary: A text for a reader that says which behavior the recipe covers, or what sets it apart from the
            formula's other recipes, such as "Very steep roots.". It may also say how the difficulty changes over the
            recipe, or why a range stops where it does.

            The text doesn't repeat ranges, steps or counts, because a consumer can show those from the axes.

            It is written in sunnbear's LaTeX notation (`sunnbear._core.problems.presentation`), with its math as
            ``$…$`` inline and ``$$…$$`` for display. The catalog's tests require a summary of every recipe of a
            shipped formula.
        n_tuples: The number of valid combinations in the evenly spread subset to keep, or None to keep every valid
            combination. It is at least ``2*d``, for the `d` parameters with several values, and at most the number of
            combinations.

            If fewer valid combinations are found, building the tuples raises a `ValueError`. Only part of the
            combinations of a very large recipe is checked, so the error can occur although enough of them are valid.

            The tuples of sunnbear's own formulas are precomputed. For any other formula, the library max-div picks the
            subset the first time that a formula object needs it, which takes from less than a second to about 40
            seconds.

            The first subset after an installation takes about half a minute longer, because max-div then compiles its
            functions.
    """

    summary: str | None = None
    n_tuples: int | None = None

    def __post_init__(self) -> None:
        """Check that `n_tuples`, if it is given, lies within its limits.

        With ``2*d`` tuples, the subset can use the lowest and the highest value of each of the `d` parameters with
        several values, whichever combinations are valid.

        Raises:
            ValueError: If `n_tuples` lies outside its limits.
        """
        if self.n_tuples is not None:
            n_varied_params = sum(len(values) > 1 for values in self.distinct_values_per_param())
            min_tuples = max(1, 2 * n_varied_params)
            if not min_tuples <= self.n_tuples <= self.n_combinations:
                raise ValueError(
                    f"The n_tuples of this recipe must lie between {min_tuples:_} and {self.n_combinations:_}, because "
                    f"it has {n_varied_params} parameters with several values and {self.n_combinations:_} combinations "
                    f"(got n_tuples={self.n_tuples:_})."
                )

    # --------------------------------------------------------------------------
    #  Combinations
    # --------------------------------------------------------------------------
    @abstractmethod
    def param_names(self) -> tuple[str, ...]:
        """Return the names of the recipe's parameters, in tuple position order."""

    @property
    @abstractmethod
    def n_combinations(self) -> int:
        """Return the number of all combinations, also those that a formula rejects; `n_tuples` doesn't change it."""

    @abstractmethod
    def combination_at(self, index: int) -> tuple[float, ...]:
        """Return the combination at this index.

        Raises:
            IndexError: If `index` is negative or at least `n_combinations`.
        """

    def combinations(self) -> Iterator[tuple[float, ...]]:
        """Yield every combination in the order of its index.

        These include the combinations that a formula rejects, and `n_tuples` doesn't limit them.
        """
        for index in range(self.n_combinations):
            yield self.combination_at(index)

    @abstractmethod
    def distinct_values_per_param(self) -> tuple[tuple[float, ...], ...]:
        """Return the sorted distinct values of each parameter."""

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
            return (
                f"An evenly spread subset of {self.n_tuples} valid combinations, out of {self._n_combinations_phrase}."
            )

    def texts_for_a_reader(self) -> tuple[str, ...]:
        """Return the recipe's texts for a reader: its summary and the sentence on its subset, if it has them."""
        return tuple(text for text in (self.summary, self.subset_summary) if text is not None)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @property
    def _n_combinations_phrase(self) -> str:
        """Return the number of combinations as a text for a reader, such as "40"."""
        return str(self.n_combinations)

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

    def distinct_values_per_param(self) -> tuple[tuple[float, ...], ...]:
        """Return the sorted values of each axis, because the combinations of every kind of grid use all of them."""
        return tuple(tuple(sorted(axis.values())) for axis in self.axes)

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
    """`ParamProductGrid` combines its axes into their Cartesian product, the last axis varying fastest."""

    _kind_in_definition: ClassVar[str] = "product_grid"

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

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @property
    def _n_combinations_phrase(self) -> str:
        r"""Return the shape of the axes' product as a phrase for a reader.

        An example is "the $100 \times 125$ combinations of the parameters' values".
        """
        shape = r" \times ".join(str(len(values)) for values in self._values_per_axis)
        return f"the ${shape}$ combinations of the parameters' values"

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
        """Check the table's rows, their values and its `n_tuples`.

        Raises:
            ValueError: If one of these holds:

                - the table has no rows;
                - a row's length differs from the number of names;
                - a value is not a valid parameter value;
                - `n_tuples` lies outside its limits.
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
        super().__post_init__()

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

    def distinct_values_per_param(self) -> tuple[tuple[float, ...], ...]:
        """Return the sorted distinct values of each column, as floats."""
        return tuple(tuple(sorted(set(map(float, column)))) for column in zip(*self.rows, strict=True))

    def definition_to_json_values(self) -> dict[str, Any]:
        """Return the table's kind, its `n_tuples`, the names of its parameters and its rows."""
        return {
            "kind": "table",
            "n_tuples": self.n_tuples,
            "param_names": list(self.names),
            "rows": [list(row) for row in self.rows],
        }
