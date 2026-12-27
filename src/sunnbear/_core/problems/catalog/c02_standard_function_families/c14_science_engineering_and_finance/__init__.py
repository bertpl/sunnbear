"""This category holds named equations of science, engineering and finance.

Each equation is dimensionless: its quantities are divided by reference values, such as the critical volume of a gas, so
that 1 equation covers all cases, such as every gas. The presentation of each formula gives the original equation, or
says what its quantities are divided by.

In most formulas, ``c`` shifts ``x``. In the following ones, a shift would move a pole or an end of the function's
domain into the interval, so ``c`` acts in another way:

- `LennardJonesAndMiePotentials` scales ``x``, so that the potential's pole at 0 stays in place;
- `PlancksLaw` stretches ``x`` about 0 for a positive ``c``, so that no frequency falls below 0;
- `RachfordRiceEquation` changes the shares of the mixture's components, so that its 2 poles stay in place.

`ColebrookEquation` also has a pole at 0, but it shifts ``x``: f is NaN at and left of the pole, so the calibrated range
of ``c`` keeps the pole outside the interval.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_diode_in_series_with_a_resistor,
    f02_annuity_value_against_the_interest_rate,
    f03_black_scholes_price_against_the_volatility,
    f04_reduced_van_der_waals_isotherm,
    f05_lennard_jones_and_mie_potentials,
    f06_keplers_equation,
    f07_colebrook_equation,
    f08_tan_x_equals_x_without_its_poles,
    f09_plancks_law,
    f10_morse_potential,
    f11_rachford_rice_equation,
)


class ScienceEngineeringAndFinance(FormulaCategory):
    """`ScienceEngineeringAndFinance` is the category of named equations of science, engineering and finance."""

    number = (2, 14)
    name = "Science, engineering and finance"
    description = (
        "Equations that scientists, engineers and financial analysts solve, such as those for the implied volatility "
        "of an option, the volume of a gas at a given pressure or the position of a planet on its "
        "orbit. Most of these equations are very steep in 1 part of the interval and nearly flat in another."
    )
