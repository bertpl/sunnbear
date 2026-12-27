import math
import random
from collections.abc import Callable
from dataclasses import dataclass

import mpmath
import pytest

from sunnbear._core.utils.math_functions.special_functions.hurwitz_zeta import hurwitz_zeta_difference

_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 100


@dataclass(frozen=True)
class _ArgumentRange:
    """This class holds a range of arguments of `hurwitz_zeta_difference`, and the bounds of the function's relative
    error there.

    ``x`` lies on the same side of the pole as ``r``. `error_bound_next_to_r` holds for an ``x`` with
    ``|x - r| <= |r - 1|/1024``, and `error_bound_elsewhere` for the ``x`` that `draw_x_minus_1` draws.

    `error_bound_elsewhere` is higher where ``x`` or ``r`` can be large, because the power ``q^-x`` then magnifies the
    rounding of ``r + offset``.
    """

    draw_q: Callable[[random.Random], float]
    draw_r_minus_1: Callable[[random.Random], float]
    draw_x_minus_1: Callable[[random.Random], float]
    error_bound_next_to_r: float
    error_bound_elsewhere: float


_ARGUMENT_RANGES = {
    "right of the pole, with r next to it, for q from 1 on": _ArgumentRange(
        draw_q=lambda rng: 2.0 ** rng.uniform(0.0, 10.0),
        draw_r_minus_1=lambda rng: 2.0 ** rng.uniform(-20.0, -2.0),
        draw_x_minus_1=lambda rng: 2.0 ** rng.uniform(-30.0, 40.0),
        error_bound_next_to_r=5e-15,
        error_bound_elsewhere=5e-15,
    ),
    "on the flat tail": _ArgumentRange(
        draw_q=lambda rng: rng.uniform(1.05, 3.0),
        draw_r_minus_1=lambda rng: 2.0 ** rng.uniform(0.0, 9.0),
        draw_x_minus_1=lambda rng: 2.0 ** rng.uniform(-10.0, 40.0),
        error_bound_next_to_r=5e-15,
        error_bound_elsewhere=2e-13,
    ),
    "on the growth right of the minimum": _ArgumentRange(
        draw_q=lambda rng: 2.0 ** rng.uniform(-20.0, -0.5),
        draw_r_minus_1=lambda rng: 2.0 ** rng.uniform(-2.0, 6.0),
        draw_x_minus_1=lambda rng: 2.0 ** rng.uniform(-10.0, 9.0),
        error_bound_next_to_r=5e-15,
        error_bound_elsewhere=2e-13,
    ),
    "between the pole and the minimum": _ArgumentRange(
        draw_q=lambda rng: 2.0 ** rng.uniform(-20.0, -1.0),
        draw_r_minus_1=lambda rng: 2.0 ** rng.uniform(-20.0, -1.0),
        draw_x_minus_1=lambda rng: 2.0 ** rng.uniform(-30.0, 3.0),
        error_bound_next_to_r=5e-15,
        error_bound_elsewhere=5e-15,
    ),
    "left of the pole, down to 0": _ArgumentRange(
        draw_q=lambda rng: 2.0 ** rng.uniform(-40.0, -1.0),
        draw_r_minus_1=lambda rng: -(2.0 ** rng.uniform(-20.0, 0.0)),
        draw_x_minus_1=lambda rng: -(2.0 ** rng.uniform(-30.0, 0.0)),
        error_bound_next_to_r=1e-14,
        error_bound_elsewhere=1e-14,
    ),
    "from -1 to 0": _ArgumentRange(
        draw_q=lambda rng: 2.0 ** rng.uniform(-40.0, 10.0),
        draw_r_minus_1=lambda rng: rng.uniform(-2.0, -1.0),
        draw_x_minus_1=lambda rng: rng.uniform(-2.0, -1.0),
        error_bound_next_to_r=5e-12,
        error_bound_elsewhere=5e-12,
    ),
    "from -2 to -1": _ArgumentRange(
        draw_q=lambda rng: 2.0 ** rng.uniform(-40.0, 10.0),
        draw_r_minus_1=lambda rng: rng.uniform(-3.0, -2.0),
        draw_x_minus_1=lambda rng: rng.uniform(-3.0, -2.0),
        error_bound_next_to_r=1e-10,
        error_bound_elsewhere=1e-10,
    ),
}


def _assert_agrees_with_mpmath(
    x_minus_1: float, offset: float, r_minus_1: float, q: float, *, relative_error_bound: float
) -> None:
    """Assert that the error of `hurwitz_zeta_difference` against mpmath is at most `relative_error_bound`.

    The error is relative to the larger of the difference and ``q^-x - q^-r``, the difference of the 1st terms of the 2
    sums. Next to an extremum of ``zeta``, the other terms cancel the 1st one, so the difference itself is much smaller
    than the terms of the 2 sums.
    """
    difference = hurwitz_zeta_difference(x_minus_1, offset, r_minus_1, q)
    # mpmath's error of zeta is an absolute one, so a value of 10^-n takes n more digits
    n_decades_below_1 = max(0, math.ceil((1.0 + min(x_minus_1, r_minus_1)) * math.log10(q)))
    with mpmath.workdps(_MPMATH_DIGITS + n_decades_below_1):
        r = 1 + mpmath.mpf(r_minus_1)
        # next to r, x_minus_1 has lost the last digits of the offset
        if abs(offset) <= 0.5 * abs(r_minus_1):
            x = r + mpmath.mpf(offset)
        else:
            x = 1 + mpmath.mpf(x_minus_1)
        exact = mpmath.zeta(x, q) - mpmath.zeta(r, q)
        first_term_difference = mpmath.mpf(q) ** -x - mpmath.mpf(q) ** -r
        error = abs(mpmath.mpf(difference) - exact)
        error_bound = relative_error_bound * max(abs(exact), abs(first_term_difference))
        assert error <= error_bound, (x_minus_1, offset, r_minus_1, q)


@pytest.mark.parametrize("range_name", list(_ARGUMENT_RANGES))
def test_hurwitz_zeta_difference_agrees_with_mpmath(range_name):
    """`hurwitz_zeta_difference` is within its bounds of mpmath's value over each range, also at an ``offset`` that is
    many orders of magnitude smaller than ``r - 1``."""
    # --- arrange ----------------------
    rng = random.Random(range_name)
    argument_range = _ARGUMENT_RANGES[range_name]
    arguments = []
    while len(arguments) < _N_RANDOM_ARGUMENTS:
        q = argument_range.draw_q(rng)
        r_minus_1 = argument_range.draw_r_minus_1(rng)
        x_minus_1 = argument_range.draw_x_minus_1(rng)
        small_offset = r_minus_1 * rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-60.0, -10.0)
        # the test leaves out powers that come close to overflowing float64
        if -math.log10(q) * (1.0 + max(x_minus_1, r_minus_1)) < 200.0:
            arguments.append((q, r_minus_1, x_minus_1, small_offset))

    # --- act / assert -----------------
    for q, r_minus_1, x_minus_1, small_offset in arguments:
        _assert_agrees_with_mpmath(
            r_minus_1 + small_offset,
            small_offset,
            r_minus_1,
            q,
            relative_error_bound=argument_range.error_bound_next_to_r,
        )
        _assert_agrees_with_mpmath(
            x_minus_1,
            x_minus_1 - r_minus_1,
            r_minus_1,
            q,
            relative_error_bound=argument_range.error_bound_elsewhere,
        )


@pytest.mark.parametrize("r_minus_1", [2.0, 0.5, -0.5])
@pytest.mark.parametrize("q", [2.0**-20, 0.75, 3.0, 64.0])
def test_hurwitz_zeta_difference_agrees_with_mpmath_where_its_method_changes(r_minus_1, q):
    """`hurwitz_zeta_difference` keeps its accuracy on both sides of ``|offset|*ln(q + 10) = 1/2``, where it changes the
    form in which it subtracts 2 terms."""
    # --- arrange ----------------------
    offset_at_change = 0.5 / math.log(q + 10.0)
    relative_distances = [side * 2.0**-j for side in (-1.0, 1.0) for j in (2, 10, 40)]
    offsets = [sign * offset_at_change * (1.0 + distance) for sign in (-1.0, 1.0) for distance in relative_distances]

    # --- act / assert -----------------
    for offset in offsets:
        _assert_agrees_with_mpmath(r_minus_1 + offset, offset, r_minus_1, q, relative_error_bound=1e-14)


@pytest.mark.parametrize(
    "x_minus_1, offset, r_minus_1, q, expected",
    [
        (0.0, -0.5, 0.5, 0.75, math.inf),  # x is the pole
        (0.5, 0.5, 0.0, 0.75, -math.inf),  # r is the pole
        (0.5, 0.0, 0.5, 0.75, 0.0),
        (2.0**11, 2.0**11 - 1.0, 1.0, 0.5, math.inf),  # zeta(x, q) overflows
        (1.0, 1.0 - 2.0**11, 2.0**11, 0.5, -math.inf),  # zeta(r, q) overflows
        (math.nan, 0.5, 0.5, 0.75, math.nan),
        (1.0, math.nan, 0.5, 0.75, math.nan),
        (1.0, 0.5, math.nan, 0.75, math.nan),
        (1.0, 0.5, 0.5, math.nan, math.nan),
        (1.0, 0.5, 0.5, 0.0, math.nan),
        (math.inf, math.inf, 0.5, 0.75, math.nan),
    ],
)
def test_hurwitz_zeta_difference_at_the_pole_and_special_values(x_minus_1, offset, r_minus_1, q, expected):
    """`hurwitz_zeta_difference` is infinite at the pole and where ``zeta`` overflows, 0 for ``offset = 0``, and NaN for
    a ``q`` that is not above 0 and for an argument that is infinite or NaN."""
    assert hurwitz_zeta_difference(x_minus_1, offset, r_minus_1, q) == pytest.approx(expected, abs=0.0, nan_ok=True)
