"""This module holds the data for checking the sign of the Airy functions and Scorer's functions next to their rightmost
root.

Where a root lies close to an extremum or on a flat tail of a function, subtracting the function's float64 value at the
root from its float64 value at an x next to the root would give rounding noise.
"""

import functools

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
)

from .mpmath_comparison_specs import X_OF_MAXIMUM_OF_AI, X_OF_MAXIMUM_OF_GI


def rightmost_root_at_c_0(_n, r_or_d, _b, *, root_without_level, origin_of_d=0.0):
    """Return the rightmost root at ``c = 0``.

    The formula subtracts the function's value at this root, unless `r_or_d` is 0: then it subtracts nothing, and the
    root is `root_without_level`.

    `origin_of_d` is the x from which the formula measures its parameter ``d``. For a formula with the parameter
    ``r``, it is 0.
    """
    if r_or_d == 0.0:
        return root_without_level
    else:
        return origin_of_d + r_or_d


def roots_to_check(root_at_c_0_of, problem, c):
    """Return the rightmost root, moved by ``c``."""
    return (RootToCheck(x=root_at_c_0_of(*problem.id.param_values) + c, sign_right_of_root=None),)


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 2.0**-30, -(2.0**-30)),
        roots_to_check=functools.partial(roots_to_check, root_at_c_0_of),
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(min_ulps=4),
    )
    # Each `root_without_level` is the rightmost zero of the Airy or Scorer function itself, computed with mpmath.
    for formula_number, root_at_c_0_of in (
        (
            (2, 7, 5, 1),
            functools.partial(
                rightmost_root_at_c_0, root_without_level=-2.338107410459767, origin_of_d=X_OF_MAXIMUM_OF_AI
            ),
        ),
        ((2, 7, 5, 2), functools.partial(rightmost_root_at_c_0, root_without_level=-1.173713222709128)),
        ((2, 7, 5, 3), functools.partial(rightmost_root_at_c_0, root_without_level=-1.018792971647471)),
        ((2, 7, 5, 4), functools.partial(rightmost_root_at_c_0, root_without_level=-2.294439682614123)),
        (
            (2, 7, 5, 5),
            functools.partial(
                rightmost_root_at_c_0, root_without_level=-0.7376403323201061, origin_of_d=X_OF_MAXIMUM_OF_GI
            ),
        ),
        ((2, 7, 5, 6), lambda r, _a, _b: r),
    )
)
