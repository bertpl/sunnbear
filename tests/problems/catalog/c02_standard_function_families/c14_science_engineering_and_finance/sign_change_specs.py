"""This module holds the data for checking the sign of the formulas of science, engineering and finance next to their
root, at ``c = 0``.

A formula that computes the difference of 2 values is exactly 0 on a band around its root. The check shows that the band
is far narrower than a solver's accuracy in x.
"""

import functools

import mpmath

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
)


def diode_root(s, d):
    """Return the voltage over the diode, from the main branch of the Lambert W function."""
    return 1 + d - mpmath.lambertw(s * mpmath.exp(s * (1 + d))).real / s


def lennard_jones_root(p, d, *_):
    """Return the distance at which the Lennard-Jones potential equals ``d``: left of the potential's minimum for ``d >=
    0``, and right of it for ``d < 0``."""
    if d >= 0:
        y = (1 + mpmath.sqrt(1 + 4 * d)) / 2
    else:
        y = (1 - mpmath.sqrt(1 + 4 * d)) / 2
    return y ** (-1 / p)


def colebrook_root(eps, reynolds_number, *_):
    """Return the friction factor, from the main branch of the Lambert W function."""
    # With s = 1/sqrt(x), g = eps/3.7, h = 2.51/Re and k = log(10)/2, the equation is g + h*s = exp(-k*s), so
    # w = k*(s + g/h) solves w*exp(w) = (k/h)*exp(k*g/h).
    g, h, k = eps / mpmath.mpf("3.7"), mpmath.mpf("2.51") / reynolds_number, mpmath.log(10) / 2
    s = mpmath.lambertw(k / h * mpmath.exp(k * g / h)).real / k - g / h
    return 1 / s**2


def tan_x_equals_x_root(a, *_):
    """Return the root of ``tan(x) = x`` next to the lower bound ``a``: 0 for a negative ``a``, and the 1st positive
    root for a positive ``a``."""
    if a < 0:
        return mpmath.mpf(0)
    else:
        return mpmath.besseljzero(mpmath.mpf(3) / 2, 1)


def planck_x_of_maximum():
    """Return the x-value of the maximum of Planck's law, from the main branch of the Lambert W function."""
    return 3 + mpmath.lambertw(-3 * mpmath.exp(-3)).real


def roots_to_check(root_at_c_0_of, problem, _c):
    """Return the root that `root_at_c_0_of` gives for the parameter values, rounded to a float64."""
    with mpmath.workdps(60):
        root = float(root_at_c_0_of(*map(mpmath.mpf, problem.id.param_values)))
    return (RootToCheck(x=root, sign_right_of_root=None),)


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0,),
        roots_to_check=functools.partial(roots_to_check, root_at_c_0_of),
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    )
    for formula_number, root_at_c_0_of in (
        ((2, 14, 1), diode_root),
        ((2, 14, 2), lambda _n, r, _b: r),
        ((2, 14, 3), lambda _k, r, _b: r),
        ((2, 14, 4), lambda _temperature, d, _a, _b: 1 + d),
        ((2, 14, 5), lennard_jones_root),
        ((2, 14, 6), lambda _q, r, _d1, _d2: r),
        ((2, 14, 7), colebrook_root),
        ((2, 14, 8), tan_x_equals_x_root),
        ((2, 14, 9), lambda d, _d1, _d2: planck_x_of_maximum() + d),
        ((2, 14, 10), lambda r, _a, _b: r),
        ((2, 14, 11), lambda r, _k_1, _k_2: r),
    )
)
