"""This module builds the data for checking the sign of the density and CDF formulas next to their root."""

from collections.abc import Iterable

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root


def sign_change_specs_of_distributions(
    formula_numbers: Iterable[tuple[int, ...]], *, sign_right_of_root: float | None
) -> tuple[SignChangeSpec, ...]:
    """Return 1 spec per formula, which checks the sign at the x-values 2 floats left and right of the root ``r + c``.

    Computing the formula's function as the plain float difference of the density or CDF at x and at the root would make
    it exactly 0 on an interval of x around the root. The width of that interval is about ``ulp(p)/abs(s)``, with ``p``
    the value at the root and ``s`` the slope there.

    Every distribution formula has ``r`` as the 3rd parameter from the end.
    """
    return tuple(
        SignChangeSpec(
            formula_number=formula_number,
            c_values=(0.05, -0.07),
            roots_to_check=lambda problem, c: (
                RootToCheck(x=problem.id.param_values[-3] + c, sign_right_of_root=sign_right_of_root),
            ),
            x_value_pairs_around_root=x_value_pairs_at_floats_from_root(2),
        )
        for formula_number in formula_numbers
    )
