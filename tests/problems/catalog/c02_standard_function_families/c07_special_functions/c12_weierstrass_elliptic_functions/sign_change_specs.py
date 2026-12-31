"""This module holds the data for checking the sign of the Weierstrass functions next to their roots."""

import functools
import math

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
)


def roots_to_check_of_elliptic_function_at_c_0(_q1, n, d, _d1, _d2):
    """Return the first, the 2 middle and the last root, or only the first root if ``n`` is 0.

    The roots lie at ``2*j - r`` and ``2*j + r``, on both sides of the pole at ``2*j``, with ``r`` the first root. A
    positive ``d`` is the offset of ``r`` from the pole at 0, and a negative ``d`` its offset from the lowest point at
    1.
    """
    if d > 0.0:
        r = d
    else:
        r = 1.0 + d
    if n == 0.0:
        return [r]
    else:
        middle_pole = 2.0 * math.ceil(0.5 * n)
        return [r, middle_pole - r, middle_pole + r, 2.0 * n + r]


def roots_to_check_of_sigma_function_at_c_0(n1, n2, _q1, _d1, _d2):
    """Return the first, the middle and the last root."""
    return [2.0 * n2, 2.0 * (n2 + n1), 2.0 * (n2 + 2.0 * n1)]


def roots_to_check(roots_to_check_at_c_0_of, problem, c):
    """Return the roots, moved by ``c``."""
    return [
        RootToCheck(x=root + c, sign_right_of_root=None) for root in roots_to_check_at_c_0_of(*problem.id.param_values)
    ]


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 2.0**-30, -(2.0**-30)),
        roots_to_check=functools.partial(roots_to_check, roots_to_check_at_c_0_of),
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(min_ulps=2),
    )
    for formula_number, roots_to_check_at_c_0_of in (
        ((2, 7, 12, 1), roots_to_check_of_elliptic_function_at_c_0),
        ((2, 7, 12, 3), roots_to_check_of_sigma_function_at_c_0),
    )
)
