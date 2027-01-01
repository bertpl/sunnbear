"""A parameter recipe specifies a formula's parameter tuples, as a grid or as a table.

A `ParamRecipe` materializes parameter tuples, and comes in 2 kinds:

- **`ParamGrid`** sweeps a grid. A grid composes 3 small pieces, innermost first::

      ParamNotation  how one axis maps grid arguments to values
          │          (DECIMAL, or a power notation, whose grid arguments are exponents)
          │
      ParamAxis      one swept parameter: a named argument grid from `start` to
          │          `stop` in steps of `step`, materialized by values() through
          │          the axis's notation (a POW2 axis emits 2^g), and optionally
          │          rounded to integers (ParamRounding)
          │
      ParamGrid      1 or more axes, combined into parameter tuples by tuples(),
                     in 1 of these ways, 1 subclass each:
                     - ParamProductGrid -> the axes' Cartesian product
                     - ParamCoupledGrid -> a coupled sweep, in which the axes
                       advance together at their own resolutions and their
                       lengths need not match
                     - ParamSubsetGrid  -> an evenly spread subset of the axes'
                       Cartesian product, of `n_tuples` tuples

- **`ParamTable`** lists its tuples one by one, for parameter values that form no grid, such as a paper's
  published values.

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

from .grid_subset_selector import GridSubsetSelectionSettings, GridSubsetSelector
from .param_axis import ParamAxis
from .param_grid_subset_spec import ParamGridSubsetSpec
from .param_values import CANONICAL_DIGITS, ParamNotation
from .precomputed_param_grid_subset_registry import PrecomputedParamGridSubsetRegistry


# ==================================================================================================
#  ParamRecipe
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamRecipe(ABC):
    r"""`ParamRecipe` is the base class of a recipe that materializes parameter tuples: a grid or a table.

    Attributes:
        summary: A text for a reader that says which behavior the recipe covers, or what sets it apart from the
            formula's other recipes, such as "Very steep roots.". It may also say how the difficulty changes over the
            recipe, or why a range stops where it does.

            The text doesn't repeat ranges, steps or counts, because a consumer can show those from the axes.

            It is written in sunnbear's LaTeX notation (`sunnbear._core.problems.presentation`), with its math as
            ``$…$`` inline and ``$$…$$`` for display. The catalog's tests require a summary of every recipe of a
            shipped formula.
    """

    summary: str | None = None

    def texts_for_a_reader(self) -> tuple[str, ...]:
        """Return the recipe's texts for a reader: its summary, if it has one."""
        if self.summary is None:
            return ()
        else:
            return (self.summary,)

    @abstractmethod
    def param_names(self) -> tuple[str, ...]:
        """Return the names of the recipe's parameters, in tuple position order."""

    @abstractmethod
    def tuples(self) -> Iterator[tuple[float, ...]]:
        """Materialize the recipe's parameter tuples."""


# ==================================================================================================
#  ParamGrid
# ==================================================================================================
@dataclass(frozen=True)
class ParamGrid(ParamRecipe):
    """`ParamGrid` is the base class of a recipe that combines 1 axis per parameter into parameter tuples.

    Each subclass combines the axes into parameter tuples in its own way, in `tuples`; the module docstring lists the
    subclasses.
    """

    axes: tuple[ParamAxis, ...]

    def param_names(self) -> tuple[str, ...]:
        """Return the axis names, in tuple position order."""
        return tuple(axis.param_name for axis in self.axes)

    def texts_for_a_reader(self) -> tuple[str, ...]:
        """Return the grid's texts for a reader: its summary, if it has one, then each axis's label and summary."""
        axis_texts = (text for axis in self.axes for text in (axis.values_label, axis.values_summary))
        return (*super().texts_for_a_reader(), *axis_texts)


# ==================================================================================================
#  ParamProductGrid
# ==================================================================================================
@dataclass(frozen=True)
class ParamProductGrid(ParamGrid):
    """`ParamProductGrid` combines its axes into their Cartesian product."""

    def tuples(self) -> Iterator[tuple[float, ...]]:
        """Materialize every combination of the axes' values, the last axis varying fastest."""
        yield from itertools.product(*self._values_per_axis)

    def tuple_index(self, index_per_axis: tuple[int, ...]) -> int:
        """Return the position of a tuple in the order of `tuples`, given the index of its value on each axis."""
        tuple_index = 0
        for index, values in zip(index_per_axis, self._values_per_axis, strict=True):
            tuple_index = tuple_index * len(values) + index
        return tuple_index

    def tuple_at(self, tuple_index: int) -> tuple[float, ...]:
        """Return the tuple at this position in `tuples`, without listing the others.

        Raises:
            IndexError: If `tuples` has no such position.
        """
        remaining_index = tuple_index
        reversed_param_tuple = []
        for values in reversed(self._values_per_axis):
            remaining_index, index = divmod(remaining_index, len(values))
            reversed_param_tuple.append(values[index])
        if remaining_index != 0:
            raise IndexError(f"The grid has no tuple with the index {tuple_index}.")
        else:
            return tuple(reversed(reversed_param_tuple))

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @functools.cached_property
    def _values_per_axis(self) -> tuple[tuple[float, ...], ...]:
        """Return the values of each axis. They are cached, because `tuple_at` needs them for every tuple."""
        return tuple(axis.values() for axis in self.axes)


# ==================================================================================================
#  ParamCoupledGrid
# ==================================================================================================
@dataclass(frozen=True)
class ParamCoupledGrid(ParamGrid):
    """`ParamCoupledGrid` combines its axes into a coupled sweep, in which they advance together.

    The axes advance together as 1 shared position moves through ``[0, 1]``, each at its own resolution (see
    `tuples`), so
    their lengths need not match, and the sweep has about as many tuples as the sum of the axes' lengths.
    """

    def tuples(self) -> Iterator[tuple[float, ...]]:
        """Advance every axis together along one shared position in ``[0, 1]``, whatever their lengths.

        Each axis divides ``[0, 1]`` into the position ranges of its values (`ParamAxis.value_position_ranges`). The
        sweep walks the *union* of all axes' boundaries from 0 to 1, emitting the current value of every axis after
        each crossing. The 5-point axis p1 (boundaries 1/8, 3/8, 5/8, 7/8) and the 3-point axis p2 (boundaries 1/4,
        3/4) of `ParamAxis.value_position_ranges` line up like this::

            shared position:  0 --+--+--+--+--+--+-- 1
                                 1/8 | 3/8 5/8 | 7/8
                                    1/4       3/4

            emitted:  (0,0) (1,0) (1,1) (2,1) (3,1) (3,2) (4,2)

        Two properties follow, and they are the whole point: each axis steps at
        its own resolution, and no axis ever loses a value — so axis lengths
        need neither match nor be reconciled, where a fixed-count sample of the
        shared position would silently skip values of the finer axis.

        Usually one coordinate steps at a time; axes whose boundaries coincide
        step together (any 2 unrounded even-length axes share the boundary
        ``1/2``). Unrounded axes of equal length reduce to a plain zip, and
        axes that each hold a single value yield exactly one tuple.

        An axis has a boundary only where its value changes, so the sweep
        never emits the same tuple twice in a row.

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
        yield tuple(ranges[0].value for ranges in per_axis)
        for _, coinciding in itertools.groupby(events, key=lambda event: event[0]):
            for _, axis in coinciding:
                indices[axis] += 1
            yield tuple(ranges[index].value for ranges, index in zip(per_axis, indices, strict=True))


# ==================================================================================================
#  ParamSubsetGrid
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class ParamSubsetGrid(ParamGrid):
    """`ParamSubsetGrid` combines its axes into an evenly spread subset of their product, of `n_tuples` tuples.

    A max-div solve chooses the combinations (`GridSubsetSelector`):

    - it puts them as far apart as it can, on the scale of each axis, linear or logarithmic;
    - for the `d` axes with more than 1 value, the subset holds the `2^d` corners: every combination of these axes'
      first and last values;
    - each value between the ends of an axis is used at least as often as the values of that axis are used on average,
      rounded down, unless `n_tuples` is too small for all axes together.

    An axis with 1 value keeps that value in every tuple and takes no part in choosing the subset.

    The tuples of sunnbear's own formulas are precomputed (`PrecomputedParamGridSubsetRegistry`), so they are the same
    on every platform. max-div runs only for other subsets, whose tuples can differ slightly between platforms:

    - the first such subset after an installation takes about half a minute, because max-div then compiles its functions
      once;
    - after that, a subset takes from less than a second to about 20 seconds, and each process caches the subsets that
      max-div chose.

    Attributes:
        n_tuples: The number of tuples: at least the number of corners, `2^d`, and at most the number of combinations of
            the axes' values. An axis of ``n > 1`` values can have all of them in the subset only if `n_tuples` is at
            least ``n + 2^d - 2``; with fewer tuples, some values stay unused.
    """

    n_tuples: int

    def __post_init__(self) -> None:
        """Check that `n_tuples` lies between the number of corners and the number of combinations of the grid.

        Raises:
            ValueError: If `n_tuples` lies outside these limits.
        """
        axis_lengths = tuple(len(axis.values()) for axis in self.axes)
        min_tuples = 2 ** sum(n_values > 1 for n_values in axis_lengths)
        max_tuples = math.prod(axis_lengths)
        if not min_tuples <= self.n_tuples <= max_tuples:
            raise ValueError(
                f"A ParamSubsetGrid of axes of lengths {axis_lengths} takes between {min_tuples} and "
                f"{max_tuples} tuples (got n_tuples={self.n_tuples})."
            )

    def tuples(self) -> Iterator[tuple[float, ...]]:
        """Materialize the subset's tuples in the order in which the axes' Cartesian product lists them.

        If the subset is precomputed, these are the stored tuples; otherwise, max-div picks them, which can take long.
        """
        precomputed_subset = PrecomputedParamGridSubsetRegistry.find(self.subset_spec)
        if precomputed_subset is not None:
            tuple_indices = precomputed_subset.tuple_indices
        else:
            tuple_indices = self.pick_tuple_indices()
        full_grid = ParamProductGrid(axes=self.axes)
        for tuple_index in tuple_indices:
            yield full_grid.tuple_at(tuple_index)

    @property
    def subset_spec(self) -> ParamGridSubsetSpec:
        """Return the spec that identifies the subset's tuples: the axes and the number of tuples."""
        return ParamGridSubsetSpec(axes=self.axes, n_tuples=self.n_tuples)

    def pick_tuple_indices(self) -> tuple[int, ...]:
        """Let max-div pick the tuples, and return their positions in the axes' Cartesian product, in ascending order.

        max-div picks the tuples even if the subset has precomputed ones.
        """
        varied_axis_indices = [i_axis for i_axis, axis in enumerate(self.axes) if len(axis.values()) > 1]
        selector = GridSubsetSelector(
            positions_per_axis=tuple(
                self.axes[i_axis].values_scaled_to_unit_interval() for i_axis in varied_axis_indices
            ),
            n_tuples=self.n_tuples,
            settings=GridSubsetSelectionSettings.for_catalog(),
        )
        full_grid = ParamProductGrid(axes=self.axes)
        tuple_indices = []
        for cell in selector.select_cells():
            index_per_axis = [0] * len(self.axes)
            for i_axis, index in zip(varied_axis_indices, cell, strict=True):
                index_per_axis[i_axis] = index
            tuple_indices.append(full_grid.tuple_index(tuple(index_per_axis)))
        return tuple(sorted(tuple_indices))

    # --------------------------------------------------------------------------
    #  Texts for a reader
    # --------------------------------------------------------------------------
    @property
    def subset_summary(self) -> str:
        r"""Return a sentence for a reader that gives the subset's size and the shape of the axes' product.

        An example: "An evenly spread subset of 500 of the $100 \times 125$ combinations of the parameters' values."
        The shape lists every axis's number of values, in tuple position order, an axis with 1 value included.
        """
        shape = r" \times ".join(str(len(axis.values())) for axis in self.axes)
        return f"An evenly spread subset of {self.n_tuples} of the ${shape}$ combinations of the parameters' values."

    def texts_for_a_reader(self) -> tuple[str, ...]:
        """Return the grid's texts for a reader: those of every grid, then the subset's summary."""
        return (*super().texts_for_a_reader(), self.subset_summary)


# ==================================================================================================
#  ParamTable
# ==================================================================================================
@dataclass(frozen=True)
class ParamTable(ParamRecipe):
    """`ParamTable` lists parameter tuples and materializes them in the order listed.

    A table holds values that form no grid, such as a paper's published values (``n = 1, 5, 15, 20``), or
    the combinations of several parameters that the paper gives, where the product of the parameters' values would
    add combinations that the paper does not give.

    Attributes:
        names: The names of the parameters, in tuple position order.
        rows: The parameter tuples, each with 1 value per name. Every value must be a valid parameter value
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

    def tuples(self) -> Iterator[tuple[float, ...]]:
        """Materialize the table's rows, in order, with each value as a float."""
        for row in self.rows:
            yield tuple(float(value) for value in row)
