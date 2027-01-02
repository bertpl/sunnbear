"""This module holds the data for comparing the formulas of science, engineering and finance with their original
equations, computed by mpmath."""

import functools

import mpmath

from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_at_fractions_from_a_to_b

from .sign_change_specs import planck_x_of_maximum

# ==================================================================================================
#  The equations
# ==================================================================================================
# Each function returns f at ``c = 0``, as the difference of the 2 sides of an equation, or of the values of a function
# at x and at the root.


def diode_equation(x, s, d):
    """Return the voltage over the diode plus the voltage over the resistor, minus the supply voltage."""
    return mpmath.exp(s * x) - 1 + x - d


def annuity_value_difference(x, n, r, _b):
    """Return the value of an annuity at the rate ``x``, minus the value at the rate ``r``."""
    value_at_x, value_at_r = ((1 - (1 + rate) ** (-n)) / rate if rate != 0 else n for rate in (x, r))
    return value_at_x - value_at_r


def black_scholes_price_difference(x, k, r, _b):
    """Return the price of an option at the volatility ``x``, minus the price at the volatility ``r``."""
    price_at_x, price_at_r = (
        mpmath.ncdf(-k / s + s / 2) - mpmath.exp(k) * mpmath.ncdf(-k / s - s / 2) if s > 0 else mpmath.mpf(0)
        for s in (x, r)
    )
    return price_at_x - price_at_r


def van_der_waals_pressure_difference(x, temperature, d, _a, _b):
    """Return the pressure at the volume ``x``, minus the pressure at the volume ``1 + d``."""
    pressure_at_x, pressure_at_root = (8 * temperature / (3 * v - 1) - 3 / v**2 for v in (x, 1 + d))
    return pressure_at_x - pressure_at_root


def lennard_jones_equation(x, p, d, _a, _b):
    """Return the energy at the distance ``x``, minus the energy level."""
    return x ** (-2 * p) - x ** (-p) - d


def kepler_equation(x, q, r, _d1, _d2):
    """Return ``F(x) - F(r)`` of Kepler's equation, with ``F(x) = x - (1 - q)*sin(x)``."""
    value_at_x, value_at_r = (angle - (1 - q) * mpmath.sin(angle) for angle in (x, r))
    return value_at_x - value_at_r


def colebrook_equation(x, eps, reynolds_number, _a, _b):
    """Return the difference of the 2 sides of the Colebrook equation at the friction factor ``x``."""
    return 1 / mpmath.sqrt(x) + 2 * mpmath.log10(
        eps / mpmath.mpf("3.7") + mpmath.mpf("2.51") / (reynolds_number * mpmath.sqrt(x))
    )


def tan_x_equals_x_equation(x, _a, _n, _d):
    """Return the difference of the 2 sides of ``tan(x) = x``, each times ``cos(x)``."""
    return mpmath.sin(x) - x * mpmath.cos(x)


def planck_law_difference(x, d, _d1, _d2):
    """Return Planck's law at the frequency ``x``, minus its value at the distance ``d`` from its maximum."""
    value_at_x, value_at_root = (
        u**3 / mpmath.expm1(u) if u != 0 else mpmath.mpf(0) for u in (x, planck_x_of_maximum() + d)
    )
    return value_at_x - value_at_root


def morse_potential_difference(x, r, _a, _b):
    """Return the energy at the distance ``x``, minus the energy at the distance ``r``."""
    # the energy (1 - exp(-u))^2 - 1 is computed as exp(-2*u) - 2*exp(-u), because subtracting 1 would cancel the
    # leading digits far out on the tail
    energy_at_x, energy_at_r = (mpmath.exp(-2 * u) - 2 * mpmath.exp(-u) for u in (x, r))
    return energy_at_x - energy_at_r


def rachford_rice_equation(x, r, k_1, k_2):
    """Return the sum of the Rachford-Rice equation for 2 components, in which x is the share that evaporates.

    The share of the 1st component in the mixture follows from ``r``, so that the sum is 0 at ``x = r``.
    """
    share_1 = (1 + r * (k_1 - 1)) * (1 - k_2) / (k_1 - k_2)
    return share_1 * (k_1 - 1) / (1 + x * (k_1 - 1)) + (1 - share_1) * (k_2 - 1) / (1 + x * (k_2 - 1))


# ==================================================================================================
#  How c acts
# ==================================================================================================
# Each function takes an x, a ``c`` and the parameters of f. It returns another x and other parameters, at which the
# equation for ``c = 0`` has the same value as f at the given x and ``c``.


def _shift_x(x, c, *params):
    """Shift x by ``c``."""
    return x - c, params


def _scale_x(x, c, *params):
    """Scale x by ``exp(c)``."""
    return x * mpmath.exp(-c), params


def _add_c_to_first_param(x, c, r, *params):
    """Add ``c`` to the 1st parameter, the root."""
    return x, (r + c, *params)


def _shift_or_stretch_x_of_planck_law(x, c, d, *params):
    """Shift x by ``c`` for a ``c`` up to 0, and stretch x about 0 for a positive ``c``, which moves the root by ``c``
    too."""
    if c > 0:
        root = planck_x_of_maximum() + d
        return x * root / (root + c), (d, *params)
    else:
        return x - c, (d, *params)


# ==================================================================================================
#  Specs
# ==================================================================================================
def equation_in_mpmath(equation, x_and_params_at_c_0, x, c, *param_values):
    """Return the value of `equation` at the x and the parameters that `x_and_params_at_c_0` gives.

    The result is None where the value exceeds `HIGHEST_ABS_FUNCTION_VALUE`, because the formula can overflow there.
    Candidate validation rejects a test problem with such values.
    """
    with mpmath.workdps(60):
        x_at_c_0, params_at_c_0 = x_and_params_at_c_0(*map(mpmath.mpf, (x, c, *param_values)))
        value = equation(x_at_c_0, *params_at_c_0)
        if abs(value) <= HIGHEST_ABS_FUNCTION_VALUE:
            return value
        else:
            return None


_x_values_across_interval = x_values_at_fractions_from_a_to_b(0.0, 0.001, 0.1, 0.5, 0.9, 1.0)


def _x_values_of_planck_law(problem, c):
    """Return x-values across the interval, without a bound that lies on the function's maximum.

    Where the root lies close to the maximum, the function's value at the maximum is extremely small, because the curve
    is flat there. The formula's error is negligible compared with the function's values elsewhere, but it exceeds
    `MpmathValue.allowed_abs_error`, which is relative to the value at that x.
    """
    x_of_maximum = float(planck_x_of_maximum())
    return tuple(x for x in _x_values_across_interval(problem, c) if abs(x - x_of_maximum) > 1e-12)


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=functools.partial(equation_in_mpmath, equation, x_and_params_at_c_0),
        x_values_at_each_c=x_values_at_each_c,
    )
    for formula_number, equation, x_and_params_at_c_0, x_values_at_each_c in (
        ((2, 14, 1), diode_equation, _shift_x, _x_values_across_interval),
        ((2, 14, 2), annuity_value_difference, _shift_x, _x_values_across_interval),
        ((2, 14, 3), black_scholes_price_difference, _shift_x, _x_values_across_interval),
        ((2, 14, 4), van_der_waals_pressure_difference, _shift_x, _x_values_across_interval),
        ((2, 14, 5), lennard_jones_equation, _scale_x, _x_values_across_interval),
        ((2, 14, 6), kepler_equation, _shift_x, _x_values_across_interval),
        ((2, 14, 7), colebrook_equation, _shift_x, _x_values_across_interval),
        ((2, 14, 8), tan_x_equals_x_equation, _shift_x, _x_values_across_interval),
        ((2, 14, 9), planck_law_difference, _shift_or_stretch_x_of_planck_law, _x_values_of_planck_law),
        ((2, 14, 10), morse_potential_difference, _shift_x, _x_values_across_interval),
        ((2, 14, 11), rachford_rice_equation, _add_c_to_first_param, _x_values_across_interval),
    )
)
