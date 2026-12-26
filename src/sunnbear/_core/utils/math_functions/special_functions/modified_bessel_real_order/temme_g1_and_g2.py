"""This module holds the 2 combinations of ``1/Gamma(1 + v)`` and ``1/Gamma(1 - v)`` in Temme's series.

``v`` is the order minus its nearest integer. `bessel_yv` also uses Temme's series, and computes the same 2 numbers in
float64, which is accurate enough for that function.
"""

import numba

from sunnbear._core.utils.double_double import DoubleDouble, PowerSeries, evaluate_power_series, two_product

# These are the Taylor coefficients of 1/Gamma(1 + v) about v = 0 (DLMF 5.7.1), as mpmath computed them at 60 digits.
# `_G1_SERIES` holds those of the odd powers, times -1, and `_G2_SERIES` those of the even powers. Each series holds its
# highest power first.
#
# For |v| <= 1/2, the float64 coefficients and the omitted terms change the sum by less than 1e-22 of its value.
_G1_SERIES = PowerSeries(
    double_double_coefficients=(
        DoubleDouble(0.00021524167411495098, -2.3758686180729364e-21),
        DoubleDouble(-0.0072189432466631, 3.6006537063394283e-19),
        DoubleDouble(0.04219773455554433, 3.3579992682480134e-18),
        DoubleDouble(0.04200263503409524, -1.4920306285650505e-18),
        DoubleDouble(-0.5772156649015329, 4.942915152430645e-18),
    ),
    float_coefficients=(
        1.1812593016974588e-16,
        5.348122539423018e-15,
        -5.100370287454476e-13,
        -7.782263439905071e-12,
        1.18127457048702e-09,
        -6.116095104481416e-09,
        -1.133027231981696e-06,
        2.013485478078824e-05,
    ),
)
_G2_SERIES = PowerSeries(
    double_double_coefficients=(
        DoubleDouble(-0.0011651675918590652, 5.659947853880981e-20),
        DoubleDouble(-0.009621971527876973, -5.300031368830263e-19),
        DoubleDouble(0.16653861138229148, 1.0189144546842026e-17),
        DoubleDouble(-0.6558780715202539, 2.137185197068536e-17),
        DoubleDouble(1.0, 0.0),
    ),
    float_coefficients=(
        1.1866922547516004e-18,
        1.2267786282382608e-15,
        -2.0583260535665066e-14,
        -3.696805618642206e-12,
        1.0434267116911005e-10,
        5.002007644469223e-09,
        -2.056338416977607e-07,
        -1.2504934821426706e-06,
        0.0001280502823881162,
    ),
)


@numba.njit
def temme_g1_and_g2(v: float) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``g1`` and ``g2`` for ``|v| <= 1/2``, within a relative error of 1e-22.

    ``g1`` and ``g2`` are the numbers with ``1/Gamma(1 + v) = g2 - v*g1`` and ``1/Gamma(1 - v) = g2 + v*g1``.

    The difference in ``g1 = (1/Gamma(1 - v) - 1/Gamma(1 + v))/(2*v)`` cancels for a small ``v``. The function therefore
    computes ``g1`` from the odd powers of the Taylor series of ``1/Gamma(1 + v)``, and ``g2`` from the even powers.
    """
    v_squared = two_product(v, v)
    return evaluate_power_series(_G1_SERIES, v_squared), evaluate_power_series(_G2_SERIES, v_squared)
