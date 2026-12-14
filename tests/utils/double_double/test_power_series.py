from fractions import Fraction

from sunnbear._core.utils.double_double import DoubleDouble
from sunnbear._core.utils.double_double.power_series import PowerSeries, evaluate_power_series


def test_from_fractions_splits_the_coefficients_highest_power_first():
    """`from_fractions` puts the lowest powers into double-doubles and the rest into floats, each highest first."""
    # --- act --------------------------
    series = PowerSeries.from_fractions([Fraction(1, 3), Fraction(2), Fraction(3), Fraction(4)], n_double_double=2)

    # --- assert -----------------------
    assert series.double_double_coefficients == (DoubleDouble(2.0, 0.0), DoubleDouble.from_fraction(Fraction(1, 3)))
    assert series.float_coefficients == (4.0, 3.0)


def test_evaluate_power_series_sums_both_parts():
    """`evaluate_power_series` adds the float64 terms of the highest powers to the double-double terms."""
    # --- arrange ----------------------
    series = PowerSeries.from_fractions([Fraction(1), Fraction(2), Fraction(3), Fraction(4)], n_double_double=2)

    # --- act --------------------------
    value = evaluate_power_series(series, DoubleDouble(0.5, 0.0))

    # --- assert -----------------------
    assert value == DoubleDouble(1.0 + 2.0 * 0.5 + 3.0 * 0.25 + 4.0 * 0.125, 0.0)
