"""This module holds the data for checking the sign of the sinc function, the Dirichlet kernel, the Fejér kernel and the
Lanczos kernel next to their root."""

import functools
import math

from tests.problems.helpers.roots_of_candidates import floats_next_to_root
from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
    x_value_pairs_at_ulps_from_root,
)

from .mpmath_comparison_specs import root_of_lanczos_kernel_at_c_0


def roots_to_check_of_sinc_function(problem, c):
    """Return the root ``n + d + c``, left of which the function has the sign that it has at the lower bound."""
    n, d = problem.id.param_values
    return (RootToCheck.with_sign_left_of_root_from_lower_bound(problem, x=n + d + c),)


def first_root_to_check_of_peaked_kernel(end_of_fall_in_pi_over_n, problem, c):
    """Return the root on the 1st fall of the Dirichlet or the Fejér kernel, rounded down to a float.

    Each kernel falls from its peak at ``x = c`` through every level of its formula, down to
    ``x = c + end_of_fall_in_pi_over_n*pi/n``.
    """
    n, _, _ = problem.id.param_values
    left, _ = floats_next_to_root(problem, c, c + end_of_fall_in_pi_over_n * math.pi / n, c=c)
    return (RootToCheck(x=left, sign_right_of_root=-1.0),)


def x_value_pairs_at_10_floats_on_each_side(_problem, root):
    """Return 10 pairs: the floats at and below `root.x`, and as many above it, without a float between the 2 sides.

    Next to a root close to a peak, the kernel changes by less than 1 unit in the last place from 1 float of x to the
    next, so a plain difference of the kernel and the level would be 0 at several floats there.
    """
    return [
        (math.nextafter(root.x, -math.inf, steps=i), math.nextafter(root.x, math.inf, steps=i + 1)) for i in range(10)
    ]


def roots_to_check_of_lanczos_kernel(problem, c):
    """Return the root at ``c = 0``, moved by ``c``."""
    n, r, _ = problem.id.param_values
    return (RootToCheck(x=root_of_lanczos_kernel_at_c_0(n, r) + c, sign_right_of_root=None),)


SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 7, 1, 1),
        c_values=(0.0, 2.0**-30),
        roots_to_check=roots_to_check_of_sinc_function,
        # Next to a root close to the maximum at 0, ``sinc(r + offset)`` and ``sinc(r)`` differ by about
        # ``pi^2*d*offset/3``, with ``r`` the root and ``offset`` the offset from it. Subtracting their float64 values
        # would give 0 on a band around the root that is wider than the distance to these x-values.
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    ),
    *(
        SignChangeSpec(
            formula_number=formula_number,
            c_values=(0.0, 2.0**-30),
            roots_to_check=functools.partial(first_root_to_check_of_peaked_kernel, end_of_fall_in_pi_over_n),
            x_value_pairs_around_root=x_value_pairs_at_10_floats_on_each_side,
        )
        # The Dirichlet kernel has a minimum below 0 close to ``3*pi/n``, and the Fejér kernel is 0 at ``2*pi/n``.
        for formula_number, end_of_fall_in_pi_over_n in (((2, 7, 1, 2), 3.0), ((2, 7, 1, 3), 2.0))
    ),
    SignChangeSpec(
        formula_number=(2, 7, 1, 4),
        c_values=(0.0, 2.0**-30, -(2.0**-30)),
        roots_to_check=roots_to_check_of_lanczos_kernel,
        x_value_pairs_around_root=x_value_pairs_at_ulps_from_root(2),
    ),
)
