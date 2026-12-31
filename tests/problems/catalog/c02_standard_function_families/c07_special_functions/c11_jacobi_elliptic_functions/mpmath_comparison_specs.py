"""This module holds the data for comparing the Jacobi elliptic functions cn and dn with mpmath, at ``c = 0``."""

import functools

import mpmath

from sunnbear._core.utils.math_functions import jacobi_quarter_period
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_from_bounds_to_root

# m = 1 - m1 needs 302 digits to hold an m1 of 2^-1000.
MPMATH_DIGITS = 350


def mpmath_jacobi_quarter_period(m1):
    """Return the quarter period of sn and cn for the parameter ``1 - m1``."""
    return mpmath.pi / (2 * mpmath.agm(1, mpmath.sqrt(m1)))


def cn_root(param_values, i_root):
    """Return the root of cn with index ``i_root`` at ``c = 0``: an odd multiple of the quarter period."""
    m1, _, _, _ = param_values
    return (2 * i_root + 1) * mpmath_jacobi_quarter_period(m1)


def dn_root(param_values, i_root):
    """Return the root with index ``i_root``, at ``c = 0``, of dn minus its value at the first root.

    A root with an even index lies right of a crest, and one with an odd index lies left of a crest.
    """
    m1, _, d, _ = param_values
    if d > 0.0:
        r = mpmath.mpf(d)
    else:
        r = mpmath.mpf(jacobi_quarter_period(m1) + d)
    if i_root % 2 == 0:
        return i_root * mpmath_jacobi_quarter_period(m1) + r
    else:
        return (i_root + 1) * mpmath_jacobi_quarter_period(m1) - r


def jacobi_elliptic_function_in_mpmath(mpmath_name, root_at_c_0_of, x, _c, *param_values):
    """Return the formula at ``c = 0``: mpmath's Jacobi elliptic function `mpmath_name`, minus its value at its first
    root."""
    with mpmath.workdps(MPMATH_DIGITS):
        m = 1 - mpmath.mpf(param_values[0])
        level = mpmath.ellipfun(mpmath_name, root_at_c_0_of(param_values, 0), m=m)
        return mpmath.ellipfun(mpmath_name, x, m=m) - level


def first_root_at_c_0(root_at_c_0_of, problem, _c):
    """Return the first root at ``c = 0``, rounded to a float64."""
    with mpmath.workdps(MPMATH_DIGITS):
        return float(root_at_c_0_of(problem.id.param_values, 0))


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=functools.partial(jacobi_elliptic_function_in_mpmath, mpmath_name, root_at_c_0_of),
        c_values=(0.0,),
        x_values_at_each_c=x_values_from_bounds_to_root(
            functools.partial(first_root_at_c_0, root_at_c_0_of),
            x_values_close_to_root=lambda problem, root: (
                root - 1e-6 * (root - problem.a),
                root + 1e-6 * (root - problem.a),
            ),
        ),
        rel_tolerance=1e-12,
    )
    for formula_number, mpmath_name, root_at_c_0_of in (((2, 7, 11, 2), "cn", cn_root), ((2, 7, 11, 3), "dn", dn_root))
)
