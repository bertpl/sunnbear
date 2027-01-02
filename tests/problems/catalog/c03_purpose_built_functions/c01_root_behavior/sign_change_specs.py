"""This module holds the data for checking the sign of these formulas next to their roots:

- the formulas with 1 root that raise a function to a power;
- the sawtooth power function;
- the formulas with an irregular root, whose sign is also checked far from the root.
"""

import functools

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root


def roots_to_check_of_power_formula(root_of, problem, c):
    """Return the root that `root_of` gives for ``c`` and the parameter values."""
    return (RootToCheck(x=root_of(c, *problem.id.param_values), sign_right_of_root=1.0, requires_zero_value=True),)


def roots_to_check_of_sawtooth_power(problem, c):
    """Return the roots of up to 3 of the teeth. The root of the tooth with index ``k`` is ``(k + c)/(n + 1)``."""
    n, _ = problem.id.param_values
    # only a tooth with ``abs(k - c*n) < (n + 1)/2`` reaches 0, and these values of k all lie within that range
    return [
        RootToCheck(x=(k + c) / (n + 1.0), sign_right_of_root=1.0) for k in sorted({0, round(0.2 * n), -round(0.2 * n)})
    ]


def x_value_pairs_of_sawtooth_power(problem, root):
    """Return the pair at ``10^-6`` of a tooth's width from the root."""
    distance = 1e-6 / (problem.id.param_values[0] + 1.0)
    return ((root.x - distance, root.x + distance),)


SIGN_CHANGE_SPECS = (
    # Next to the root, a power can underflow to 0, so the formula's linear term sets the sign. The values of ``c`` put
    # the root away from 0, because next to a root at 0 the linear term underflows too.
    *(
        SignChangeSpec(
            formula_number=formula_number,
            c_values=(0.3, -0.7),
            roots_to_check=functools.partial(roots_to_check_of_power_formula, root_of),
            x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
        )
        for formula_number, root_of in (
            ((3, 1, 1, 1), lambda c, q_pos, _q_neg: c / (2.0 + q_pos)),
            ((3, 1, 1, 2), lambda c, *_: c),
            ((3, 1, 1, 3), lambda c, *_: c),
            ((3, 1, 3, 2), lambda c, _p, _z0, b: b * c),
            ((3, 1, 4, 1), lambda c, *_: c),
            ((3, 1, 4, 3), lambda c, *_: c),
        )
    ),
    SignChangeSpec(
        formula_number=(3, 1, 4, 2),
        c_values=(0.05,),
        roots_to_check=roots_to_check_of_sawtooth_power,
        x_value_pairs_around_root=x_value_pairs_of_sawtooth_power,
    ),
    *(SignChangeSpec.for_sign_of_x_minus_c((3, 1, 6, i)) for i in range(1, 6)),
)
