"""This module holds the data for checking the sign of the formulas of a high dynamic range next to their root, and of
the functions that have the sign of ``x - c`` on the whole interval, next to their root and far from it."""

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
)


def roots_to_check_of_high_dynamic_range_formula(problem, c):
    """Return the root, which ``c`` moves by ``c`` times the interval's width ``d1 + d2``.

    A formula without the parameter ``r`` has its root at ``x = 0`` for ``c = 0``.
    """
    params = dict(zip(problem.id.param_names, problem.id.param_values, strict=True))
    root = params.get("r", 0.0) + (params["d1"] + params["d2"]) * c
    return (RootToCheck(x=root, sign_right_of_root=1.0),)


SIGN_CHANGE_SPECS = (
    # These specs cover the formulas of a high dynamic range that have both parameters ``d1`` and ``d2``, also those
    # that are added later. Some of them are flat around the root.
    *(
        SignChangeSpec(
            formula_number=formula.number,
            c_values=(0.0, 2.0**-30, 0.25, -0.25),
            roots_to_check=roots_to_check_of_high_dynamic_range_formula,
            x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
        )
        for formula in FormulaRegistry.formulas()
        if formula.number[:3] == (3, 2, 1) and {"d1", "d2"} <= set(formula.param_names)
    ),
    # This spec covers the line times exponential.
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 1, 4)),
    # This spec covers the line with noise. Additive noise changes the sign many times, so test problems with it are
    # left out.
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 2, 2), is_checked=lambda problem: problem.id.param_values[1] == 0.0),
    # These specs cover "Log-scale smooth noise - multiplicative" and "Log-scale smooth noise - power".
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 2, 4)),
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 2, 5)),
    # This spec covers the line with ripples.
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 4, 1)),
    # This spec covers the line times stepped exponential.
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 7, 1)),
)
