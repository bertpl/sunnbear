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

When an axis's notation builds each grid value (`ParamNotation.build_value_from_argument`),
it rounds the notation's argument to `CANONICAL_DIGITS` significant digits, so values print
short, are easy for a person to scan, and reproduce exactly.
"""

import itertools
import math
from abc import ABC, abstractmethod
from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from fractions import Fraction
from typing import NamedTuple, assert_never

from .grid_subset_selector import GridSubsetSelectionSettings, GridSubsetSelector
from .param_values import CANONICAL_DIGITS, ParamNotation, _round_argument

# A grid endpoint or step may drift from an integer ratio by this much (relative) and still
# count as aligned — the same float slack the round() in ParamAxis.values() already tolerates.
# Derived as one decade coarser than the canonical snap, so no input whose noise the snap
# would erase anyway can fail alignment (the extra decade also covers the float error of the
# ratio computation itself).
_ALIGNMENT_TOL = 10.0 ** (1 - CANONICAL_DIGITS)


def _decimal_places(x: float) -> int:
    """Count the decimal places in `x`'s shortest round-trip form (0 for an integer).

    Uses the float's `repr` — the shortest string that round-trips — so it
    matches exactly how a spelling writes the argument, not the full binary
    expansion (`0.1` reads as one place, not seventeen).
    """
    exponent = Decimal(repr(x)).normalize().as_tuple().exponent
    return -exponent if isinstance(exponent, int) and exponent < 0 else 0


# ==================================================================================================
#  ParamRounding
# ==================================================================================================
class ParamRounding(StrEnum):
    """`ParamRounding` is a way for a `ParamAxis` to round the values of its grid to integers.

    An axis on a logarithmic scale for a parameter that must be an integer, such as a polynomial's degree, rounds its
    values this way. A value halfway between 2 integers that the rounding allows goes to the larger one, so the nearest
    odd integer of 10 is 11.

    Most members round each value on its own. `NEAREST_ODD_EVEN_INTEGER` rounds by the value's position on the grid:
    the value with the largest magnitude goes to the nearest even integer, a value an odd number of grid points away
    from it to the nearest odd integer, and a value an even number of grid points away to the nearest even integer.

    On a coarse logarithmic grid, rounding to the nearest integer gives mostly even values, such as 10, 32, 100 and
    316. There, `NEAREST_ODD_EVEN_INTEGER` gives odd and even integers alike, and the value of the largest magnitude
    stays unchanged when it is even, as a power of the base such as 1000 or 1024 is.
    """

    NEAREST_INTEGER = "nearest_integer"
    NEAREST_ODD_INTEGER = "nearest_odd_integer"
    NEAREST_EVEN_INTEGER = "nearest_even_integer"
    NEAREST_ODD_EVEN_INTEGER = "nearest_odd_even_integer"

    def round_values(self, values: Sequence[float]) -> tuple[float, ...]:
        """Return the values of a grid, in grid order, each rounded to the nearest integer of this kind, as floats.

        A tie goes to the larger integer. For `NEAREST_ODD_EVEN_INTEGER`, the parity alternates from the last of the
        values with the largest magnitude, which goes to an even integer.
        """
        match self:
            case ParamRounding.NEAREST_INTEGER:
                return tuple(float(math.floor(value + 0.5)) for value in values)
            case ParamRounding.NEAREST_ODD_INTEGER:
                return tuple(self._round_to_nearest_odd_integer(value) for value in values)
            case ParamRounding.NEAREST_EVEN_INTEGER:
                return tuple(self._round_to_nearest_even_integer(value) for value in values)
            case ParamRounding.NEAREST_ODD_EVEN_INTEGER:
                i_largest_magnitude = max(range(len(values)), key=lambda i: (abs(values[i]), i))
                rounded_values = []
                for i, value in enumerate(values):
                    if (i - i_largest_magnitude) % 2 == 0:
                        rounded_values.append(self._round_to_nearest_even_integer(value))
                    else:
                        rounded_values.append(self._round_to_nearest_odd_integer(value))
                return tuple(rounded_values)
            case _:
                assert_never(self)

    @property
    def latex_operator(self) -> str:
        r"""Return the LaTeX operator, such as ``\mathrm{odd}``, around `start` and `stop` in a rounded axis's label."""
        match self:
            case ParamRounding.NEAREST_INTEGER:
                return r"\mathrm{round}"
            case ParamRounding.NEAREST_ODD_INTEGER:
                return r"\mathrm{odd}"
            case ParamRounding.NEAREST_EVEN_INTEGER:
                return r"\mathrm{even}"
            case ParamRounding.NEAREST_ODD_EVEN_INTEGER:
                return r"\mathrm{oddeven}"
            case _:
                assert_never(self)

    @property
    def rounding_phrase(self) -> str:
        """Return the phrase that names this rounding, for use in a sentence for a reader."""
        match self:
            case ParamRounding.NEAREST_INTEGER:
                return "rounded to the nearest integer"
            case ParamRounding.NEAREST_ODD_INTEGER:
                return "rounded to the nearest odd integer"
            case ParamRounding.NEAREST_EVEN_INTEGER:
                return "rounded to the nearest even integer"
            case ParamRounding.NEAREST_ODD_EVEN_INTEGER:
                return (
                    "rounded to the nearest even integer at the value of the largest magnitude, and to the nearest odd "
                    "and the nearest even integer alternately along the grid from that value"
                )
            case _:
                assert_never(self)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _round_to_nearest_odd_integer(value: float) -> float:
        """Return the odd integer nearest `value`, the larger one on a tie, as a float."""
        # an odd integer is 2*k + 1, so round (value - 1)/2 to the nearest k
        return float(2 * math.floor((value - 1.0) / 2.0 + 0.5) + 1)

    @staticmethod
    def _round_to_nearest_even_integer(value: float) -> float:
        """Return the even integer nearest `value`, the larger one on a tie, as a float."""
        return float(2 * math.floor(value / 2.0 + 0.5))


# ==================================================================================================
#  ValuePositionRange
# ==================================================================================================
class ValuePositionRange(NamedTuple):
    """`ValuePositionRange` is 1 value of a `ParamAxis` with its position range: where in ``[0, 1]`` it applies.

    `ParamAxis.value_position_ranges` explains the positions.
    """

    value: float
    position_start: Fraction
    position_stop: Fraction


# ==================================================================================================
#  ParamAxis
# ==================================================================================================
@dataclass(frozen=True)
class ParamAxis:
    """One swept parameter: a named argument grid from `start` to `stop` in steps of `step`.

    The grid lives in the notation's *argument* space — the value itself for
    DECIMAL, the exponent for a power notation — and is **inclusive of both
    endpoints**: unlike Python's half-open ``range``, ``stop`` is materialized,
    so ``start=0, stop=2, step=1`` yields three points (a POW2 axis with that
    grid yields values ``1.0, 2.0, 4.0``).

    An axis with a `rounding` rounds its notation's values to integers, so several grid points can give the same
    value; the axis yields each value once. Only an axis of a logarithmic notation takes a rounding. On such an axis
    the value of the largest magnitude is always the last one, so `ParamRounding.NEAREST_ODD_EVEN_INTEGER` always
    rounds the axis's last value to an even integer.
    """

    param_name: str  # name of the parameter this axis sweeps, e.g. "p1" (descriptive)
    start: float
    stop: float
    step: float
    notation: ParamNotation = ParamNotation.DECIMAL
    rounding: ParamRounding | None = None

    def __post_init__(self) -> None:
        """Validate that the grid is well-formed: positive step, ordered and aligned endpoints.

        Alignment, both forgiving float noise in the inputs — the multiple-of-step
        check within `_ALIGNMENT_TOL`, the decimal-places check by judging the
        rounded form of each quantity (the argument as a spelling writes it, e.g. the ``1.2`` of ``2^1.2``),
        not the raw float:

        - `start` and `stop` carry no more decimal places than `step`, so no grid
          value ever displays more precision than the step implies (a `0.05`
          endpoint on a `0.2` step would surface a stray second decimal). A
          single-point axis (``start == stop``) is exempt — with no spacing there
          is no step precision to honor.
        - ``(stop - start)`` is an integer multiple of `step`, so the grid lands
          exactly on `stop` rather than stopping short of the inclusive endpoint.

        An axis with a `rounding` must have a logarithmic notation: the roundings exist for integer parameters swept on
        a logarithmic scale, such as a polynomial's degree.
        """
        if self.rounding is not None and not self.notation.is_logarithmic:
            raise ValueError(
                f"ParamAxis rounding={self.rounding} needs a logarithmic notation (got notation={self.notation})."
            )
        if self.step <= 0.0:
            raise ValueError(f"ParamAxis step must be > 0 (got {self.step}).")
        if self.stop < self.start:
            raise ValueError(f"ParamAxis stop must be >= start (got {self.start}..{self.stop}).")
        if self.start != self.stop:
            step_places = _decimal_places(_round_argument(self.step))
            for name, endpoint in (("start", self.start), ("stop", self.stop)):
                if _decimal_places(_round_argument(endpoint)) > step_places:
                    raise ValueError(
                        f"ParamAxis {name}={endpoint} has more decimal places than step={self.step}; "
                        "grid values would display more precision than the step implies."
                    )
        ratio = (self.stop - self.start) / self.step
        if abs(ratio - round(ratio)) > _ALIGNMENT_TOL * max(1.0, abs(ratio)):
            raise ValueError(
                f"ParamAxis (stop - start) must be an integer multiple of step "
                f"(got start={self.start}, stop={self.stop}, step={self.step}); the grid would not land on stop."
            )

    def values(self) -> tuple[float, ...]:
        """Return the axis's values, each value once, sorted ascending or descending as the unrounded grid runs."""
        return tuple(value_position_range.value for value_position_range in self.value_position_ranges())

    def values_scaled_to_unit_interval(self) -> tuple[float, ...]:
        """Return each value of `values` as a position in ``[0, 1]``: 0 for the first value and 1 for the last.

        The scale is that of the axis: linear for a decimal axis, and logarithmic for an axis of a power notation. The
        positions are computed from the rounded values, so they are unevenly spaced where rounding makes the values
        uneven on that scale.

        A rounded axis can hold the value 0, which has no logarithm. The value 0 is placed where a value of 1/2 would
        lie, so on the logarithmic scale it lies as far from 1 as the value 2 does. An axis with 1 value has the
        position 0.
        """
        values = self.values()
        if self.is_logarithmic:
            values = tuple(math.log(abs(value) if value != 0.0 else 0.5) for value in values)
        if len(values) == 1:
            return (0.0,)
        else:
            return tuple((value - values[0]) / (values[-1] - values[0]) for value in values)

    def value_position_ranges(self) -> tuple[ValuePositionRange, ...]:
        """Return each value of `values` with its position range in ``[0, 1]``, for a coupled sweep.

        The grid points sit evenly on ``[0, 1]``: point ``k`` of ``n`` at ``k / (n - 1)``, so a point's position is
        linear in its grid argument, which for a power notation is the exponent.

        Each point applies on its interval, from the edge below it to the edge above it:

        - **between 2 neighboring points**, the edge is the midpoint between them;
        - **at the ends**, the edges are 0 and 1, so a single-point axis applies on all of ``[0, 1]``.

        A 5-point and a 3-point axis divide ``[0, 1]`` like this::

            p1 (5 points):  0  |  1  |  2  |  3  |  4      boundaries: 1/8 3/8 5/8 7/8
            p2 (3 points):  0     |     1     |     2      boundaries:   1/4     3/4

        When several grid points round to the same value, the axis yields that value once, with 1 range, so the axis has
        a boundary only where its value changes. The positions are exact fractions.

        The values follow the direction of the unrounded grid, ascending or descending, for every rounding. Where each
        value's range lies depends on the rounding:

        - **a rounding that keeps the rounded values in order**, as each member that rounds each value on its own does:
          each value's range is the union of its own grid points' intervals;
        - **`ParamRounding.NEAREST_ODD_EVEN_INTEGER`**, which can put the rounded values of neighboring points out of
          order: the ranges sit side by side in the order of the values, each covering as many grid points' intervals
          as there are points that round to its value, and need not cover the value's own grid points.
        """
        values_per_grid_point = self._values_per_grid_point()
        n_points = len(values_per_grid_point)
        # the points' intervals have their edges at 0, at the midpoints between neighboring points, and at 1
        edges = [Fraction(0), *(Fraction(2 * k + 1, 2 * (n_points - 1)) for k in range(n_points - 1)), Fraction(1)]
        n_points_per_value = Counter(values_per_grid_point)
        is_descending = self.notation.build_value_from_argument(self.stop) < self.notation.build_value_from_argument(
            self.start
        )
        value_position_ranges = []
        i_first = 0
        for value in sorted(n_points_per_value, reverse=is_descending):
            i_next = i_first + n_points_per_value[value]
            value_position_ranges.append(ValuePositionRange(value, edges[i_first], edges[i_next]))
            i_first = i_next
        return tuple(value_position_ranges)

    # --------------------------------------------------------------------------
    #  Texts for a reader
    # --------------------------------------------------------------------------
    @property
    def is_logarithmic(self) -> bool:
        """Return whether the axis's values lie on a logarithmic scale."""
        return self.notation.is_logarithmic

    @property
    def values_label(self) -> str:
        r"""Return a short text for a reader that gives the axis's values.

        The text gives the axis's `start` and `stop`, written in the axis's notation, with an arrow between them; for an
        axis with a rounding, the operator of that rounding encloses both, as in
        ``$\mathrm{odd}(2^{0.05} \rightarrow 2^{10})$``.

        A rounded axis's `start` and `stop` need not be values of the parameter: ``2^{0.05}`` is 1.035, and the values
        of that axis start at 1.

        An axis with 1 value gives that value alone.

        The text names neither the parameter nor the number of values, and is in sunnbear's LaTeX notation, with its
        math between dollar signs.
        """
        if len(self.values()) == 1:
            return f"${self._latex_of_single_value}$"
        else:
            start_to_stop = rf"{self.notation.spell_argument_in_latex(self.start)} \rightarrow "
            start_to_stop += self.notation.spell_argument_in_latex(self.stop)
            if self.rounding is None:
                return f"${start_to_stop}$"
            else:
                return f"${self.rounding.latex_operator}({start_to_stop})$"

    @property
    def values_summary(self) -> str:
        """Return a sentence for a reader that gives the axis's values with their step and rounding.

        An example: "All values from $2^{0.05}$ to $2^{10}$ on a logarithmic scale, by factors of $2^{0.05}$, rounded
        to the nearest odd integer." An axis with 1 value gives "The single value $3$.". Like `values_label`, the
        sentence gives the axis's `start` and `stop` and does not name the parameter.
        """
        if len(self.values()) == 1:
            return f"The single value ${self._latex_of_single_value}$."
        else:
            start = self.notation.spell_argument_in_latex(self.start)
            stop = self.notation.spell_argument_in_latex(self.stop)
            summary = f"All values from ${start}$ to ${stop}$ {self.notation.step_phrase(self.step)}"
            if self.rounding is None:
                return f"{summary}."
            else:
                return f"{summary}, {self.rounding.rounding_phrase}."

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @property
    def _latex_of_single_value(self) -> str:
        """Return the LaTeX of the value of an axis with 1 value.

        The value is the axis's `start`, written in the axis's notation; for a rounded axis, it is the axis's rounded
        value, written as a decimal, because a rounded value need not be a power of the notation's base.
        """
        if self.rounding is None:
            return self.notation.spell_argument_in_latex(self.start)
        else:
            return ParamNotation.DECIMAL.spell_argument_in_latex(self.values()[0])

    def _values_per_grid_point(self) -> tuple[float, ...]:
        """Return 1 value per grid point, repeated values included, rounded by the axis's `rounding` if it has one.

        Each argument ``start + i * step`` is rounded to the decimal places of `start` and `step`, which removes its
        accumulated float error also where the grid crosses 0: the rounding to `CANONICAL_DIGITS` significant digits in
        `ParamNotation.build_value_from_argument` leaves an error such as 2.2e-16 in place of 0. The grid is never
        empty (``stop >= start`` with ``step > 0`` gives at least one point, which the coupled sweep relies on).
        """
        n_points = round((self.stop - self.start) / self.step) + 1
        decimal_places = max(_decimal_places(_round_argument(self.step)), _decimal_places(_round_argument(self.start)))
        values = [
            self.notation.build_value_from_argument(round(self.start + i * self.step, decimal_places))
            for i in range(n_points)
        ]
        if self.rounding is None:
            return tuple(values)
        else:
            return self.rounding.round_values(values)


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
        yield from itertools.product(*(axis.values() for axis in self.axes))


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

    The first subset after an installation takes about half a minute, because max-div then compiles its functions once.
    After that, a subset takes from less than a second to about 20 seconds, and each process caches the subsets that it
    chose.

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
        """Materialize the subset's tuples in the order of `GridSubsetSelector.select_cells`, the corners first."""
        values_per_axis = [axis.values() for axis in self.axes]
        varied_axis_indices = [i_axis for i_axis, values in enumerate(values_per_axis) if len(values) > 1]
        selector = GridSubsetSelector(
            positions_per_axis=tuple(
                self.axes[i_axis].values_scaled_to_unit_interval() for i_axis in varied_axis_indices
            ),
            n_tuples=self.n_tuples,
            settings=GridSubsetSelectionSettings.from_environment(),
        )
        for cell in selector.select_cells():
            param_tuple = [values[0] for values in values_per_axis]
            for i_axis, index in zip(varied_axis_indices, cell, strict=True):
                param_tuple[i_axis] = values_per_axis[i_axis][index]
            yield tuple(param_tuple)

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
