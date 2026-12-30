import itertools
import math
from fractions import Fraction

import pytest

from sunnbear._core.problems.core import (
    ParamAxis,
    ParamCoupledGrid,
    ParamNotation,
    ParamProductGrid,
    ParamRounding,
    ParamSubsetGrid,
    ParamTable,
)
from sunnbear._core.problems.core.grid_subset_selector import GridSubsetSelectionSettings, GridSubsetSelector


# ==================================================================================================
#  ParamRounding
# ==================================================================================================
@pytest.mark.parametrize(
    "rounding, value, expected",
    [
        (ParamRounding.NEAREST_INTEGER, 2.4, 2.0),
        (ParamRounding.NEAREST_INTEGER, 2.5, 3.0),  # a tie goes to the larger integer
        (ParamRounding.NEAREST_ODD_INTEGER, 1.0, 1.0),
        (ParamRounding.NEAREST_ODD_INTEGER, 1.995, 1.0),
        (ParamRounding.NEAREST_ODD_INTEGER, 2.0, 3.0),  # a tie goes to the larger integer
        (ParamRounding.NEAREST_ODD_INTEGER, 9.9, 9.0),
        (ParamRounding.NEAREST_ODD_INTEGER, 10.0, 11.0),  # a tie goes to the larger integer
        (ParamRounding.NEAREST_EVEN_INTEGER, 1.0, 2.0),  # a tie goes to the larger integer
        (ParamRounding.NEAREST_EVEN_INTEGER, 2.9, 2.0),
        (ParamRounding.NEAREST_EVEN_INTEGER, 3.1, 4.0),
    ],
)
def test_rounding_gives_the_nearest_integer_of_its_kind(rounding, value, expected):
    """Each rounding, applied to a single value, gives the nearest integer of its kind, and the larger one on a tie."""
    # --- act / assert -----------------
    assert rounding.round_values((value,)) == (expected,)


@pytest.mark.parametrize(
    "values, expected",
    [
        # the last value has the largest magnitude and goes to an even integer; the parity alternates from there
        ((1.0, 1.4, 2.6, 3.9), (1.0, 2.0, 3.0, 4.0)),
        # the first value has the largest magnitude, on a grid of negative values
        ((-10.0, -6.3, -4.0), (-10.0, -7.0, -4.0)),
        # of 2 values with the largest magnitude, the last one goes to an even integer; ties go to the larger integer
        ((3.0, 1.0, 3.0), (4.0, 1.0, 4.0)),
        ((5.0,), (6.0,)),
    ],
)
def test_odd_even_rounding_alternates_the_parity_from_the_value_of_the_largest_magnitude(values, expected):
    """`NEAREST_ODD_EVEN_INTEGER` rounds the value of the largest magnitude to an even integer, and the other values
    to odd and even integers alternately along the grid."""
    # --- act / assert -----------------
    assert ParamRounding.NEAREST_ODD_EVEN_INTEGER.round_values(values) == expected


_LATEX_OPERATOR_AND_PHRASE_CASES = [
    (ParamRounding.NEAREST_INTEGER, r"\mathrm{round}", "rounded to the nearest integer"),
    (ParamRounding.NEAREST_ODD_INTEGER, r"\mathrm{odd}", "rounded to the nearest odd integer"),
    (ParamRounding.NEAREST_EVEN_INTEGER, r"\mathrm{even}", "rounded to the nearest even integer"),
    (
        ParamRounding.NEAREST_ODD_EVEN_INTEGER,
        r"\mathrm{oddeven}",
        "rounded to the nearest even integer at the value of the largest magnitude, and to the nearest odd and the "
        "nearest even integer alternately along the grid from that value",
    ),
]


def test_latex_operator_and_phrase_cases_cover_every_rounding():
    """The cases of `test_rounding_latex_operator_and_phrase` name every rounding."""
    assert {rounding for rounding, _, _ in _LATEX_OPERATOR_AND_PHRASE_CASES} == set(ParamRounding)


@pytest.mark.parametrize("rounding, latex_operator, rounding_phrase", _LATEX_OPERATOR_AND_PHRASE_CASES)
def test_rounding_latex_operator_and_phrase(rounding, latex_operator, rounding_phrase):
    """Each rounding gives the operator of an axis's label and the phrase of its summary."""
    assert (rounding.latex_operator, rounding.rounding_phrase) == (latex_operator, rounding_phrase)


# ==================================================================================================
#  ParamAxis
# ==================================================================================================
def test_axis_decimal_values_are_grid_rounded():
    # --- arrange ----------------------
    axis = ParamAxis("p1", 0.0, 1.0, step=0.2)

    # --- act / assert -----------------
    assert axis.values() == (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)


@pytest.mark.parametrize("step", [0.05, 0.1])
def test_axis_crossing_0_holds_0_exactly(step):
    """A decimal grid from -1.2 to 1.2 holds 0 exactly; ``-1.2 + 24*0.05`` alone is 2.2e-16 in float64."""
    # --- arrange ----------------------
    axis = ParamAxis("d", -1.2, 1.2, step=step)

    # --- act --------------------------
    values = axis.values()

    # --- assert -----------------------
    assert 0.0 in values
    assert all(value == 0.0 or abs(value) >= step / 2 for value in values)


@pytest.mark.parametrize(
    "notation, start, stop, values, spellings",
    [
        (ParamNotation.POW2, 0.0, 2.0, (1.0, 2.0, 4.0), ["1", "2", "4"]),
        (ParamNotation.POW10, -1.0, 1.0, (0.1, 1.0, 10.0), ["0.1", "1", "10"]),
        (ParamNotation.NEG_POW2, 0.0, 2.0, (-1.0, -2.0, -4.0), ["-1", "-2", "-4"]),
        (ParamNotation.NEG_POW10, -1.0, 1.0, (-0.1, -1.0, -10.0), ["-0.1", "-1", "-10"]),
    ],
)
def test_axis_power_values(notation, start, stop, values, spellings):
    """A power axis sweeps the exponent; its values are powers of the base, or their negatives, spelled
    canonically."""
    # --- arrange ----------------------
    axis = ParamAxis("p1", start, stop, step=1.0, notation=notation)

    # --- act / assert -----------------
    assert axis.values() == values
    assert [ParamNotation.spell_value_canonically(v) for v in axis.values()] == spellings


@pytest.mark.parametrize("value", [3.0, 1e-05, -1e-05, 1e16, -3.5, 0.0])
def test_axis_single_point_preserves_value_exactly(value):
    """Values whose repr uses exponent notation must survive materialization intact."""
    assert ParamAxis("p1", value, value, step=1.0).values() == (value,)


@pytest.mark.parametrize(
    "start, stop, step",
    [(-1e-05, -1e-05, 1.0), (1e-09, 1e-09, 1.0), (0.0, 0.0, 1.0), (-1.0, -1.0, 0.25)],
)
def test_axis_never_yields_an_empty_grid(start, stop, step):
    """An empty grid would make coupled sweeps index out of range."""
    assert len(ParamAxis("p1", start, stop, step).values()) >= 1


@pytest.mark.parametrize(
    "axis, values",
    [
        (
            ParamAxis("n", 0.0, 3.0, 0.1, ParamNotation.POW10, ParamRounding.NEAREST_ODD_INTEGER),
            (
                1,
                3,
                5,
                7,
                11,
                13,
                15,
                19,
                25,
                31,
                39,
                51,
                63,
                79,
                101,
                125,
                159,
                199,
                251,
                317,
                399,
                501,
                631,
                795,
                1001,
            ),
        ),
        (
            ParamAxis("n", 0.0, 3.0, 0.1, ParamNotation.POW10, ParamRounding.NEAREST_EVEN_INTEGER),
            (
                2,
                4,
                6,
                8,
                10,
                12,
                16,
                20,
                26,
                32,
                40,
                50,
                64,
                80,
                100,
                126,
                158,
                200,
                252,
                316,
                398,
                502,
                630,
                794,
                1000,
            ),
        ),
        # 1, 3.16, 10, 31.6, 100, 316, 1000: the last goes to even, and the parity alternates from there
        (
            ParamAxis("n", 0.0, 3.0, 0.5, ParamNotation.POW10, ParamRounding.NEAREST_ODD_EVEN_INTEGER),
            (2.0, 3.0, 10.0, 31.0, 100.0, 317.0, 1000.0),
        ),
        # 1, 1.26, 1.58, 1.995, 2.51, 3.16 round to 1, 2, 1, 2, 3, 4, out of order; the axis yields each value once,
        # ascending
        (
            ParamAxis("n", 0.0, 0.5, 0.1, ParamNotation.POW10, ParamRounding.NEAREST_ODD_EVEN_INTEGER),
            (1.0, 2.0, 3.0, 4.0),
        ),
        # a negative power axis runs from -1 down to -100, and its values follow that direction
        (
            ParamAxis("n", 0.0, 2.0, 1.0, ParamNotation.NEG_POW10, ParamRounding.NEAREST_INTEGER),
            (-1.0, -10.0, -100.0),
        ),
    ],
)
def test_rounded_axis_yields_each_value_once(axis, values):
    """A rounded axis yields each value once, in the direction of its unrounded grid, even where rounding puts
    neighboring values out of order."""
    # --- act / assert -----------------
    assert axis.values() == tuple(float(value) for value in values)


def test_axis_rejects_a_rounding_of_a_notation_that_is_not_logarithmic():
    """Only an axis of a logarithmic notation takes a rounding."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="logarithmic notation"):
        ParamAxis("n", 1.0, 5.0, 1.0, ParamNotation.DECIMAL, ParamRounding.NEAREST_INTEGER)


@pytest.mark.parametrize(
    "axis, expected",
    [
        (
            ParamAxis("p1", 0.0, 2.0, 1.0),
            [(0.0, 0, Fraction(1, 4)), (1.0, Fraction(1, 4), Fraction(3, 4)), (2.0, Fraction(3, 4), 1)],
        ),
        (ParamAxis("p1", 5.0, 5.0, 1.0), [(5.0, 0, 1)]),
        (
            # the 5 grid values 1, 1.26, 1.58, 2.0, 2.51 round to 1, 1, 2, 2, 3
            ParamAxis("p1", 0.0, 0.4, 0.1, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
            [(1.0, 0, Fraction(3, 8)), (2.0, Fraction(3, 8), Fraction(7, 8)), (3.0, Fraction(7, 8), 1)],
        ),
        (
            # the 6 grid values round to 1, 2, 1, 2, 3, 4: the values 1 and 2 each get the intervals of 2 grid points
            ParamAxis("p1", 0.0, 0.5, 0.1, ParamNotation.POW10, ParamRounding.NEAREST_ODD_EVEN_INTEGER),
            [
                (1.0, 0, Fraction(3, 10)),
                (2.0, Fraction(3, 10), Fraction(7, 10)),
                (3.0, Fraction(7, 10), Fraction(9, 10)),
                (4.0, Fraction(9, 10), 1),
            ],
        ),
    ],
)
def test_axis_value_position_ranges(axis, expected):
    """Each value applies on 1 range of ``[0, 1]``, which covers as many grid points' intervals as there are grid points
    that round to it."""
    # --- act --------------------------
    value_position_ranges = axis.value_position_ranges()

    # --- assert -----------------------
    assert value_position_ranges == tuple(expected)


def test_coupled_sweep_with_tiny_magnitude_axis():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 2.0, 1.0), ParamAxis("p2", -1e-05, -1e-05, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [
        (0.0, -1e-05),
        (1.0, -1e-05),
        (2.0, -1e-05),
    ]


@pytest.mark.parametrize(
    "start, stop, step",
    [
        (0.0, 1.0, 0.0),  # step not positive
        (0.0, 1.0, -0.1),  # step not positive
        (2.0, 1.0, 0.5),  # stop before start
        (0.0, 0.9, 0.2),  # grid would not land on stop (0.9 / 0.2 = 4.5)
        (0.05, 0.85, 0.2),  # start carries a finer decimal than the step
    ],
)
def test_axis_rejects_bad_grid(start, stop, step):
    with pytest.raises(ValueError):
        ParamAxis("p1", start, stop, step)


@pytest.mark.parametrize("noise", [1e-13, -1e-13, 2.5e-13])
def test_axis_alignment_forgives_snap_erasable_noise(noise):
    """The invariant behind the derived tolerance: noise the canonical snap erases cannot fail alignment."""
    # --- act --------------------------
    axis = ParamAxis("p1", 0.0, 1.0 + noise, step=0.25)

    # --- assert -----------------------
    assert axis.values() == (0.0, 0.25, 0.5, 0.75, 1.0)


def test_axis_alignment_rejects_misalignment_beyond_snap_noise():
    """A genuinely off-grid stop (integer endpoints, so the places check cannot mask it) is rejected."""
    with pytest.raises(ValueError, match="integer multiple"):
        ParamAxis("p1", 0.0, 1000000001.0, step=4.0)  # ratio 250000000.25: off by 1e-9 relative


def test_axis_forgives_float_noise_in_endpoints():
    """Decimal places are counted on the canonical form, so noise the snap erases can't fail the check."""
    # --- arrange ----------------------
    noisy_stop = 0.1 + 0.2  # 0.30000000000000004: 17 raw decimal places, 1 canonical

    # --- act --------------------------
    axis = ParamAxis("p1", 0.0, noisy_stop, step=0.1)

    # --- assert -----------------------
    assert axis.values() == (0.0, 0.1, 0.2, 0.3)


def test_axis_accepts_offset_but_clean_grid():
    """An offset lattice (1,3,5,7 on step 2) is valid: the endpoints are no finer than the step."""
    # --- act --------------------------
    values = ParamAxis("p1", 1.0, 7.0, 2.0).values()

    # --- assert -----------------------
    assert values == (1.0, 3.0, 5.0, 7.0)


# ==================================================================================================
#  ParamProductGrid and ParamCoupledGrid
# ==================================================================================================
def test_product_grid():
    # --- arrange ----------------------
    grid = ParamProductGrid(axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 5.0, 6.0, 1.0)))

    # --- act / assert -----------------
    assert list(grid.tuples()) == [(0.0, 5.0), (0.0, 6.0), (1.0, 5.0), (1.0, 6.0)]


def test_coupled_grid_same_lengths():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 5.0, 6.0, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [(0.0, 5.0), (1.0, 6.0)]


def test_coupled_grid_unequal_lengths():
    """Axes advance one coordinate at a time along a shared axis; lengths need not match."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 4.0, 1.0), ParamAxis("p2", 0.0, 2.0, 1.0)),  # 5 values, 3 values
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert tuples == [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (2.0, 1.0), (3.0, 1.0), (3.0, 2.0), (4.0, 2.0)]


@pytest.mark.parametrize("n_p1, n_p2", [(5, 3), (32, 50), (101, 11), (7, 7), (2, 9)])
def test_coupled_grid_covers_every_value(n_p1, n_p2):
    """No axis ever loses a value, and consecutive tuples differ in exactly the stepping axes."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, float(n_p1 - 1), 1.0), ParamAxis("p2", 0.0, float(n_p2 - 1), 1.0)),
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert {t[0] for t in tuples} == {float(i) for i in range(n_p1)}  # every p1 value appears
    assert {t[1] for t in tuples} == {float(i) for i in range(n_p2)}  # every p2 value appears
    assert max(n_p1, n_p2) <= len(tuples) <= (n_p1 - 1) + (n_p2 - 1) + 1
    assert all(a != b for a, b in itertools.pairwise(tuples))  # no repeats
    assert all(a <= b for a, b in itertools.pairwise(tuples))  # monotone in both axes


def test_coupled_grid_equal_lengths_is_a_zip():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 3.0, 1.0), ParamAxis("p2", 10.0, 13.0, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [
        (0.0, 10.0),
        (1.0, 11.0),
        (2.0, 12.0),
        (3.0, 13.0),
    ]


def test_coupled_grid_all_single_value_axes():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 3.0, 3.0, 1.0), ParamAxis("p2", 7.0, 7.0, 1.0)),
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [(3.0, 7.0)]


def test_coupled_grid_coinciding_boundaries_step_together():
    """Axes whose position ranges share a boundary advance in the same step (2- and 4-value axes share 1/2)."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 0.0, 3.0, 1.0)),  # 2 values, 4 values
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [
        (0.0, 0.0),
        (0.0, 1.0),
        (1.0, 2.0),  # both axes crossed the shared boundary 1/2 in one step
        (1.0, 3.0),
    ]


def test_coupled_grid_with_a_rounded_axis_follows_the_grid_argument():
    """A rounded axis advances only at the boundary where its value changes, and no tuple repeats."""
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(
            # p1's values are 1, 1, 2, 2, 3
            ParamAxis("p1", 0.0, 0.4, 0.1, ParamNotation.POW10, ParamRounding.NEAREST_INTEGER),
            # p2 has 5 values, at the same positions as p1's grid points
            ParamAxis("p2", 0.0, 4.0, 1.0),
        ),
    )

    # --- act / assert -----------------
    assert list(grid.tuples()) == [(1.0, 0.0), (1.0, 1.0), (2.0, 2.0), (2.0, 3.0), (3.0, 4.0)]


def test_product_grid_mixed_notations_survive_combining_into_tuples():
    """Each axis's notation determines its values in the assembled tuples: the POW2 axis gives powers of 2."""
    # --- arrange ----------------------
    grid = ParamProductGrid(
        axes=(ParamAxis("p1", 0.0, 1.0, 1.0), ParamAxis("p2", 0.0, 1.0, 1.0, ParamNotation.POW2)),
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert tuples == [(0.0, 1.0), (0.0, 2.0), (1.0, 1.0), (1.0, 2.0)]


def test_coupled_grid_three_axes():
    # --- arrange ----------------------
    grid = ParamCoupledGrid(
        axes=(
            ParamAxis("p1", 0.0, 2.0, 1.0),
            ParamAxis("p2", 0.0, 1.0, 1.0),
            ParamAxis("p3", 0.0, 3.0, 1.0),
        ),
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert {t[0] for t in tuples} == {0.0, 1.0, 2.0}
    assert {t[1] for t in tuples} == {0.0, 1.0}
    assert {t[2] for t in tuples} == {0.0, 1.0, 2.0, 3.0}
    assert tuples[0] == (0.0, 0.0, 0.0)
    assert tuples[-1] == (2.0, 1.0, 3.0)


@pytest.mark.parametrize(
    "axis, expected",
    [
        (ParamAxis("p", 2.0, 4.0, 0.5), (0.0, 0.25, 0.5, 0.75, 1.0)),
        (ParamAxis("p", -10.0, 10.0, 5.0, ParamNotation.POW2), (0.0, 0.25, 0.5, 0.75, 1.0)),
        (ParamAxis("p", -4.0, 0.0, 2.0, ParamNotation.NEG_POW10), (0.0, 0.5, 1.0)),
        # 1, 2, 3, 4, 6, 8: the rounded values are not evenly spaced on the logarithmic scale
        (
            ParamAxis("p", 0.0, 3.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
            tuple(math.log(value) / math.log(8.0) for value in (1.0, 2.0, 3.0, 4.0, 6.0, 8.0)),
        ),
        # 0, 2, 4, 8: the value 0 counts as 1/2
        (
            ParamAxis("p", -1.0, 3.0, 1.0, ParamNotation.POW2, ParamRounding.NEAREST_EVEN_INTEGER),
            (0.0, 0.5, 0.75, 1.0),
        ),
        (ParamAxis("p", 3.0, 3.0, 1.0), (0.0,)),
    ],
)
def test_axis_scales_its_values_to_the_unit_interval(axis, expected):
    """The positions are linear in the value for a decimal axis, and in its logarithm for an axis of a power
    notation."""
    # --- act / assert -----------------
    assert axis.values_scaled_to_unit_interval() == pytest.approx(expected, rel=1e-15, abs=1e-15)


def test_axis_grid_with_large_magnitude_values():
    assert ParamAxis("p1", 1e16, 3e16, step=1e16).values() == (1e16, 2e16, 3e16)


# ==================================================================================================
#  ParamSubsetGrid
# ==================================================================================================
def _subset_grid(n_tuples: int, summary: str | None = None) -> ParamSubsetGrid:
    """Return a subset grid of 3 axes, of 10, 1 and 10 values."""
    return ParamSubsetGrid(
        axes=(ParamAxis("a", 0.0, 9.0, 1.0), ParamAxis("b", 5.0, 5.0, 1.0), ParamAxis("c", 0.0, 0.9, 0.1)),
        n_tuples=n_tuples,
        summary=summary,
    )


@pytest.mark.parametrize("n_tuples", [12, 25])
def test_subset_grid_spreads_over_the_axes_with_more_than_1_value(n_tuples):
    """The subset holds the corners first and every value of every axis; an axis with 1 value keeps it throughout."""
    # --- arrange ----------------------
    grid = _subset_grid(n_tuples)

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert len(set(tuples)) == n_tuples
    assert tuples[:4] == [(0.0, 5.0, 0.0), (0.0, 5.0, 0.9), (9.0, 5.0, 0.0), (9.0, 5.0, 0.9)]
    assert {t[0] for t in tuples} == set(grid.axes[0].values())
    assert {t[1] for t in tuples} == {5.0}
    assert {t[2] for t in tuples} == set(grid.axes[2].values())


def test_subset_grid_takes_the_cells_of_the_grid_subset_selector():
    """The subset's tuples are the values at the cells that `GridSubsetSelector` picks for the axes that vary."""
    # --- arrange ----------------------
    grid = _subset_grid(20)
    a_axis, _, c_axis = grid.axes
    selector = GridSubsetSelector(
        positions_per_axis=(a_axis.values_scaled_to_unit_interval(), c_axis.values_scaled_to_unit_interval()),
        n_tuples=20,
        settings=GridSubsetSelectionSettings.from_environment(),
    )

    # --- act --------------------------
    tuples = list(grid.tuples())

    # --- assert -----------------------
    assert tuples == [(a_axis.values()[i], 5.0, c_axis.values()[k]) for i, k in selector.select_cells()]


_AXES_OF_10_1_AND_10_VALUES = (
    ParamAxis("a", 0.0, 9.0, 1.0),
    ParamAxis("b", 5.0, 5.0, 1.0),
    ParamAxis("c", 0.0, 9.0, 1.0),
)


@pytest.mark.parametrize(
    "axes, min_tuples, max_tuples",
    [
        (_AXES_OF_10_1_AND_10_VALUES, 4, 100),
        ((ParamAxis("a", 1.0, 40.0, 1.0), ParamAxis("b", 5.0, 5.0, 1.0)), 2, 40),
        ((ParamAxis("a", 1.0, 1.0, 1.0),), 1, 1),
    ],
)
def test_subset_grid_takes_every_size_from_the_corners_to_all_combinations(axes, min_tuples, max_tuples):
    """The smallest and the largest size give that many distinct tuples, and a size beyond them raises a
    `ValueError`."""
    # --- act / assert -----------------
    for n_tuples in (min_tuples, max_tuples):
        assert len(set(ParamSubsetGrid(axes=axes, n_tuples=n_tuples).tuples())) == n_tuples
    for n_tuples in (min_tuples - 1, max_tuples + 1):
        with pytest.raises(ValueError, match="A ParamSubsetGrid of axes of lengths"):
            ParamSubsetGrid(axes=axes, n_tuples=n_tuples)


# ==================================================================================================
#  ParamTable
# ==================================================================================================
def test_table_yields_its_rows_in_order_as_floats():
    """A table yields its rows in the order listed, with every value as a float."""
    # --- arrange ----------------------
    table = ParamTable(names=("n", "a"), rows=((5, 0.5), (1, 0.25), (20, 1e-05)))

    # --- act --------------------------
    tuples = list(table.tuples())

    # --- assert -----------------------
    assert table.param_names() == ("n", "a")
    assert tuples == [(5.0, 0.5), (1.0, 0.25), (20.0, 1e-05)]
    assert all(isinstance(value, float) for row in tuples for value in row)


@pytest.mark.parametrize(
    "names, rows, message",
    [
        (("n",), (), "at least 1 row"),
        (("n", "a"), ((1.0, 2.0), (3.0,)), "1 value for each"),
        (("n",), ((3.141592653589793,),), "not a valid parameter value"),
    ],
)
def test_table_rejects_a_malformed_table(names, rows, message):
    """A table without rows, with a row of the wrong length, or with an invalid value raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        ParamTable(names=names, rows=rows)


# ==================================================================================================
#  Summaries
# ==================================================================================================
@pytest.mark.parametrize(
    "recipe, expected",
    [
        (
            ParamProductGrid(axes=(ParamAxis("b", 0.0, 1.0, 0.5),), summary=r"The sweep of $\param{b}$."),
            r"The sweep of $\param{b}$.",
        ),
        (
            ParamProductGrid(
                axes=(ParamAxis("b", 0.0, 1.0, 0.5, ParamNotation.POW2),), summary="A sweep in powers of 2."
            ),
            "A sweep in powers of 2.",
        ),
        (ParamProductGrid(axes=(ParamAxis("b", 0.0, 1.0, 0.5, ParamNotation.POW10),)), None),
        (ParamTable(names=("n",), rows=((1.0,),), summary="The published values."), "The published values."),
        (ParamTable(names=("n",), rows=((1.0,),)), None),
    ],
)
def test_recipe_holds_its_summary(recipe, expected):
    """A grid or a table holds the summary that it is given, and None by default."""
    assert recipe.summary == expected


# ==================================================================================================
#  Texts for a reader
# ==================================================================================================
@pytest.mark.parametrize(
    "axis, label, summary",
    [
        (
            ParamAxis("b", 0.05, 10.0, 0.05, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
            r"$\mathrm{odd}(2^{0.05} \rightarrow 2^{10})$",
            "All values from $2^{0.05}$ to $2^{10}$ on a logarithmic scale, by factors of $2^{0.05}$, rounded to the "
            "nearest odd integer.",
        ),
        (
            ParamAxis("n", 0.0, 3.0, 0.5, ParamNotation.POW10, ParamRounding.NEAREST_EVEN_INTEGER),
            r"$\mathrm{even}(1 \rightarrow 10^{3})$",
            "All values from $1$ to $10^{3}$ on a logarithmic scale, by factors of $10^{0.5}$, rounded to the nearest "
            "even integer.",
        ),
        (
            ParamAxis("n", 0.0, 3.0, 0.02, ParamNotation.POW10, ParamRounding.NEAREST_ODD_EVEN_INTEGER),
            r"$\mathrm{oddeven}(1 \rightarrow 10^{3})$",
            "All values from $1$ to $10^{3}$ on a logarithmic scale, by factors of $10^{0.02}$, rounded to the nearest "
            "even integer at the value of the largest magnitude, and to the nearest odd and the nearest even integer "
            "alternately along the grid from that value.",
        ),
        (
            ParamAxis("w", -3.0, 1.0, 0.2, ParamNotation.POW10),
            r"$10^{-3} \rightarrow 10$",
            "All values from $10^{-3}$ to $10$ on a logarithmic scale, by factors of $10^{0.2}$.",
        ),
        (ParamAxis("p", -0.4, 2.0, 0.2), r"$-0.4 \rightarrow 2$", "All values from $-0.4$ to $2$ in steps of $0.2$."),
        (ParamAxis("b", 30.0, 30.0, 1.0, ParamNotation.POW2), "$2^{30}$", "The single value $2^{30}$."),
        # both grid points, 1 and 2^0.5, round to 1, so the axis has 1 value, written as that rounded value
        (
            ParamAxis("n", 0.0, 0.5, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
            "$1$",
            "The single value $1$.",
        ),
    ],
)
def test_axis_values_label_and_summary(axis, label, summary):
    """An axis gives its `start`, `stop`, step and rounding in a label and a summary; an axis with 1 value gives only
    that value."""
    assert (axis.values_label, axis.values_summary) == (label, summary)


@pytest.mark.parametrize("notation", list(ParamNotation))
def test_axis_is_logarithmic_as_its_notation(notation):
    """An axis is logarithmic exactly when its notation is."""
    assert ParamAxis("p", 0.0, 1.0, 0.5, notation).is_logarithmic is notation.is_logarithmic


@pytest.mark.parametrize(
    "recipe, expected",
    [
        (
            ParamProductGrid(axes=(ParamAxis("a", 0.0, 1.0, 0.5), ParamAxis("b", 1.0, 1.0, 1.0)), summary="The sweep."),
            (
                "The sweep.",
                r"$0 \rightarrow 1$",
                "All values from $0$ to $1$ in steps of $0.5$.",
                "$1$",
                "The single value $1$.",
            ),
        ),
        (
            _subset_grid(20, summary="The spread."),
            (
                "The spread.",
                r"$0 \rightarrow 9$",
                "All values from $0$ to $9$ in steps of $1$.",
                "$5$",
                "The single value $5$.",
                r"$0 \rightarrow 0.9$",
                "All values from $0$ to $0.9$ in steps of $0.1$.",
                r"An evenly spread subset of 20 of the $10 \times 1 \times 10$ combinations of the "
                "parameters' values.",
            ),
        ),
        (ParamTable(names=("n",), rows=((1.0,),), summary="The published values."), ("The published values.",)),
        (ParamTable(names=("n",), rows=((1.0,),)), ()),
    ],
)
def test_recipe_texts_for_a_reader(recipe, expected):
    """A recipe's texts are its summary, if any, then each grid axis's label and summary, then a subset grid's size."""
    assert recipe.texts_for_a_reader() == expected
