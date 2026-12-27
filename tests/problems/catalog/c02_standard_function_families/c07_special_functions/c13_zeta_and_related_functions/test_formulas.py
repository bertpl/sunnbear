"""The formulas of the Riemann zeta function and the polylogarithm change their sign next to their root, and the zeta
function's formula agrees with mpmath."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import CRange, FormulaRegistry
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

_ZETA_NUMBER = (2, 7, 13, 1)
_POLYLOGARITHM_NUMBER = (2, 7, 13, 2)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44
# On the flat tail, zeta - 1 falls to about 2^-257. mpmath's error of zeta is an absolute one, so such a small value
# needs about 80 more digits.
_MPMATH_DIGITS = 150


@pytest.mark.parametrize(
    "formula_number, root_at_c_0_fun",
    [
        pytest.param(_ZETA_NUMBER, lambda p, d, *_: p + d, id="riemann_zeta_function"),
        pytest.param(_POLYLOGARITHM_NUMBER, lambda *_: 0.0, id="polylogarithm"),
    ],
)
@pytest.mark.parametrize("c", [0.0, 2.0**-32, -(2.0**-32)])
def test_formula_changes_sign_next_to_its_root(formula_number, root_at_c_0_fun, c):
    """At ``2^-44`` of the interval's width on each side of its root, or halfway to the bound if that is closer, every
    candidate is nonzero, with the same sign as at the bound on that side.

    On the approach of ``zeta`` to its limit 1, the 2 values of ``zeta`` differ by about ``2^-r*ln(2)*offset``, with
    ``r`` the root and ``offset`` the offset from it.

    A plain difference of the 2 float64 values would therefore be 0 on a band around the root wider than ``2^-44`` of
    the interval's width.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        a, b = candidate.a, candidate.b
        root = root_at_c_0_fun(*candidate.id.param_values) + c
        distance = (b - a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        value_left = candidate.xc_fun(root - min(distance, 0.5 * (root - a)), c)
        value_right = candidate.xc_fun(root + min(distance, 0.5 * (b - root)), c)
        is_positive_at_a = candidate.xc_fun(a, 0.0) > 0.0
        assert (value_left > 0.0) == is_positive_at_a, candidate.id
        assert (value_right > 0.0) != is_positive_at_a, candidate.id
        assert value_left != 0.0, candidate.id
        assert value_right != 0.0, candidate.id


def _reference_value_of_zeta_formula(x, c, p, d):
    """Return ``zeta(u) - zeta(1 + d)`` for ``p = 1``, with ``u`` the shifted or stretched x, else ``zeta(x - c)``."""
    if p == 1.0:
        # left of the pole, the domain runs from the pole to the left, so x - 1, c and d are mirrored
        side = math.copysign(1.0, d)
        distance_from_pole = mpmath_shifted_or_stretched_position(
            side * (mpmath.mpf(x) - 1), side * c, side * d, math.inf
        )
        return mpmath.zeta(1 + side * distance_from_pole) - mpmath.zeta(1 + mpmath.mpf(d))
    else:
        return mpmath.zeta(mpmath.mpf(x) - mpmath.mpf(c))


@pytest.mark.parametrize("signed_share_of_c_range_end", [-0.25, 0.0, 0.25])
def test_zeta_formula_agrees_with_mpmath(signed_share_of_c_range_end):
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively.

    The x-values run from each bound to ``2^-20`` of that bound's distance from the root, and ``c`` is 0 or a quarter of
    the c-range's lower or upper end.
    """
    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(FormulaRegistry.formula_from_number(_ZETA_NUMBER)):
        c_range = c_range_or_rejection_reason(candidate)
        assert isinstance(c_range, CRange), candidate.id
        c = signed_share_of_c_range_end * (c_range.c_max if signed_share_of_c_range_end > 0.0 else -c_range.c_min)
        p, d, _, _ = candidate.id.param_values
        a, b, root = candidate.a, candidate.b, p + d + c
        x_values = [a, b]
        for bound in (a, b):
            x_values += [root + share * (bound - root) for share in (2.0**-20, 0.37, 0.83)]
        for x in x_values:
            with mpmath.workdps(_MPMATH_DIGITS):
                expected = float(_reference_value_of_zeta_formula(x, c, p, d))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x, c)
