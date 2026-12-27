"""This module holds the 2 real branches of the Lambert W function, minus a level.

``W(x)`` is a solution ``w`` of ``w*exp(w) = x`` (DLMF 4.13.1). The equation has 2 real solutions for ``-1/e < x < 0``,
and 1 for ``x >= 0``, so ``W`` has 2 real branches. Both start at ``x = -1/e``, where they are -1 and have an infinite
slope:

- **the main branch**, ``W_0``, increases from there. It is 0 at ``x = 0``, and grows a little more slowly than a
  logarithm for a large ``x``;
- **the 2nd branch**, ``W_-1``, decreases from there, to -infinity at ``x = 0``.

`lambert_w_minus_level` first computes ``W(x) + 1``, by 1 of 3 iterative methods:

- **next to -1/e, Newton's method** on ``(s - 1)*exp(s) + 1 = e*(x + 1/e)``, with ``s = W(x) + 1``. It starts from the
  series of ``W`` about ``-1/e`` (DLMF 4.13.9_1). Solving for ``W(x) + 1`` instead of ``W(x)`` keeps the digits that
  ``W(x)`` loses where it is close to -1;
- **on the rest of the main branch, below `_HIGHEST_X_OF_HALLEY_ITERATION`, Halley's method** on ``w*exp(w) = x``;
- **elsewhere, Newton's method** on ``w + log|w| = log|x|``, which is nearly linear in ``w`` for a large ``|w|``. It
  starts from the first 2 terms of the asymptotic expansions of ``W`` (DLMF 4.13.10 and 4.13.11).

Next to the root ``r``, the x-value at which ``W(r)`` is the level, subtracting the level from ``W(x)`` would cancel the
leading digits.

Next to ``r``, the function therefore solves an equation for the difference ``D = W(x) - W(r)``. With
``s_r = W(r) + 1``, that equation follows from ``w*exp(w) = x`` at ``x`` and at ``r``::

    (D - 1)*exp(D) + 1 + s_r*expm1(D) = e*(x - r)*exp(-s_r)

Every term is 0 at the root, so evaluating the equation next to the root cancels no leading digits.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/4.13).
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import expm1_minus_argument

# This is the float nearest to -1/e, where both branches start. It lies about 1.2e-17 below -1/e.
LOWEST_X_OF_LAMBERT_W = -0.36787944117144233

# Newton's method on (s - 1)*exp(s) + 1 = e*(x + 1/e) runs where e*(x + 1/e) is below this value. The series that it
# starts from converges below 1, and is more accurate for a smaller e*(x + 1/e).
_HIGHEST_SCALED_DISTANCE_OF_ITERATION_NEXT_TO_START = 0.25
# On the main branch, Halley's method runs below this x. The starting value of Newton's method on w + log|w| = log|x|
# contains the logarithm of log|x|, so that method needs an x well above 1.
_HIGHEST_X_OF_HALLEY_ITERATION = 3.0

# The function refines the difference D = W(x) - level where |D| is below both of the next limits.
#
# This limit is relative to |level + 1|. Beyond it, the subtraction loses at most about 1 digit.
_HIGHEST_RELATIVE_DIFFERENCE_TO_REFINE = 0.1
# Beyond this limit, D can be so negative that the equation for D loses digits, because its slope shrinks as exp(D).
_HIGHEST_ABS_DIFFERENCE_TO_REFINE = 0.5
# The refinement needs exp(level + 1) and its reciprocal, which are finite up to this |level + 1|. W(x) + 1 exceeds it
# only for an |x| above 2^1000 or below 2^-1000.
_HIGHEST_ABS_LEVEL_PLUS_1_OF_REFINEMENT = 700.0
# Up to this |level + 1|, the refinement uses distances to the start to compute the offset from the root.
_HIGHEST_ABS_LEVEL_PLUS_1_NEXT_TO_START = 0.5

# With each of these numbers of steps, the iteration reaches float64 accuracy everywhere in its range.
_N_NEWTON_STEPS_NEXT_TO_START = 4
_N_HALLEY_STEPS = 6
_N_NEWTON_STEPS_OF_LOG_EQUATION = 8
_N_NEWTON_STEPS_OF_DIFFERENCE = 3


@numba.njit
def lambert_w_minus_level(x: float, level_plus_1: float, is_main_branch: bool) -> float:
    """Return ``W(x) - level`` on 1 of the 2 real branches of ``W``, with ``level = level_plus_1 - 1``.

    The result keeps its accuracy next to -1/e, and next to the root, the x-value at which ``W(x)`` is the level:

    - where the result lies within 1/2 of 0 and ``|level|`` is below 699, its error is at most the effect of a few ulps
      in ``x`` plus a relative error of 3e-15;
    - elsewhere, its error is at most a few ulps of ``|W(x)| + |level|``.

    The function takes `LOWEST_X_OF_LAMBERT_W`, the float nearest to -1/e, as the start of both branches. ``W`` has no
    real value at that float, which lies about 1.2e-17 below -1/e.

    So next to the start, the function returns ``W`` at an x-value 1.2e-17 further right than ``x``, which is less than
    the distance between 2 floats there.

    A level that the branch does not reach is allowed: one below -1 on the main branch, or above -1 on the 2nd branch.
    The result then has the same sign at every ``x``, positive on the main branch and negative on the 2nd one.

    Args:
        x: The x-value. At or below the start, ``W(x)`` counts as -1. On the 2nd branch, ``x`` has to be below 0.
        level_plus_1: The level plus 1, because a float64 of the level itself would lose the digits of a level close
            to -1.
        is_main_branch: Whether ``W`` is the main branch; otherwise, it is the 2nd branch.
    """
    difference = _lambert_w_plus_1(x, is_main_branch) - level_plus_1
    # The condition on the relative difference is never met for a level that the branch does not reach, because
    # |difference| is then at least |level_plus_1|.
    needs_refinement = (
        abs(difference) < _HIGHEST_RELATIVE_DIFFERENCE_TO_REFINE * abs(level_plus_1)
        and abs(difference) < _HIGHEST_ABS_DIFFERENCE_TO_REFINE
        and abs(level_plus_1) < _HIGHEST_ABS_LEVEL_PLUS_1_OF_REFINEMENT
    )
    if needs_refinement:
        return _refined_difference(difference, x, level_plus_1)
    else:
        return difference


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _lambert_w_plus_1(x: float, is_main_branch: bool) -> float:
    """Return ``W(x) + 1``, by 1 of the 3 iterative methods of the module docstring, or 0 at and below the start."""
    distance_from_start = x - LOWEST_X_OF_LAMBERT_W
    scaled_distance_from_start = math.e * distance_from_start
    if distance_from_start <= 0.0:
        return 0.0
    elif scaled_distance_from_start < _HIGHEST_SCALED_DISTANCE_OF_ITERATION_NEXT_TO_START:
        return _lambert_w_plus_1_next_to_start(scaled_distance_from_start, is_main_branch)
    elif is_main_branch and x < _HIGHEST_X_OF_HALLEY_ITERATION:
        return _lambert_w_by_halley_method(x) + 1.0
    else:
        return _lambert_w_by_log_equation(x) + 1.0


@numba.njit
def _lambert_w_plus_1_next_to_start(scaled_distance_from_start: float, is_main_branch: bool) -> float:
    """Return ``s = W(x) + 1`` by Newton's method on ``(s - 1)*exp(s) + 1 = e*(x + 1/e)``.

    `scaled_distance_from_start` is ``e*(x + 1/e)``, above 0.
    """
    # s starts from the first 3 terms of the series in p = ±sqrt(2*e*(x + 1/e)), whose sign gives the branch
    p = math.sqrt(2.0 * scaled_distance_from_start)
    if not is_main_branch:
        p = -p
    s = p * (1.0 - p / 3.0 + 11.0 / 72.0 * p * p)
    for _ in range(_N_NEWTON_STEPS_NEXT_TO_START):
        s -= (_integral_from_0_of_t_times_exp_t(s) - scaled_distance_from_start) / (s * math.exp(s))
    return s


@numba.njit
def _lambert_w_by_halley_method(x: float) -> float:
    """Return ``w = W(x)`` on the main branch by Halley's method on ``w*exp(w) = x``, starting from ``log(1 + x)``.

    ``x`` is below `_HIGHEST_X_OF_HALLEY_ITERATION`, and not next to the start of the branch, where ``w + 1`` goes to 0
    and the iteration divides by it.
    """
    w = math.log1p(x)
    for _ in range(_N_HALLEY_STEPS):
        exp_w = math.exp(w)
        residual = w * exp_w - x
        w -= residual / (exp_w * (w + 1.0) - 0.5 * (w + 2.0) * residual / (w + 1.0))
    return w


@numba.njit
def _lambert_w_by_log_equation(x: float) -> float:
    """Return ``w = W(x)`` by Newton's method on ``w + log|w| = log|x|``.

    ``x`` is above `_HIGHEST_X_OF_HALLEY_ITERATION` on the main branch, and below 0 on the 2nd branch. The starting
    value of the iteration has the sign of ``log|x|``, which gives the branch.
    """
    log_abs_x = math.log(abs(x))
    w = log_abs_x - math.log(abs(log_abs_x))
    for _ in range(_N_NEWTON_STEPS_OF_LOG_EQUATION):
        w -= (w + math.log(abs(w)) - log_abs_x) / (1.0 + 1.0 / w)
    return w


@numba.njit
def _refined_difference(difference: float, x: float, level_plus_1: float) -> float:
    """Return ``D = W(x) - level`` by Newton's method on the equation for ``D`` in the module docstring.

    `difference` is ``D`` with the rounding error of the subtraction, from which the iteration starts.
    """
    # --- the offset from the root r -------------
    if abs(level_plus_1) < _HIGHEST_ABS_LEVEL_PLUS_1_NEXT_TO_START:
        # Next to the start, the floats lie too far apart to hold r. The distances of x and r from the start hold more
        # digits.
        root_distance_from_start = _integral_from_0_of_t_times_exp_t(level_plus_1) / math.e
        offset_from_root = (x - LOWEST_X_OF_LAMBERT_W) - root_distance_from_start
    else:
        # r is computed with exp(level_plus_1), not exp(level), because computing the level can round, and for a large
        # |level| that rounding error would move r by many ulps.
        offset_from_root = x - (level_plus_1 - 1.0) * math.exp(level_plus_1) / math.e
    # --- the iteration --------------------------
    right_side = math.e * offset_from_root * math.exp(-level_plus_1)
    for _ in range(_N_NEWTON_STEPS_OF_DIFFERENCE):
        left_side = _integral_from_0_of_t_times_exp_t(difference) + level_plus_1 * math.expm1(difference)
        difference -= (left_side - right_side) / ((difference + level_plus_1) * math.exp(difference))
    return difference


@numba.njit
def _integral_from_0_of_t_times_exp_t(s: float) -> float:
    """Return the integral of ``t*exp(t)`` from 0 to ``s``, ``(s - 1)*exp(s) + 1``, accurately next to ``s = 0``.

    The value is ``e*(x + 1/e)`` for the ``x`` at which ``W(x) + 1 = s``.
    """
    # This is the equal form s*(exp(s) - 1) - (exp(s) - 1 - s), whose 2 terms are about s^2 and s^2/2 next to 0
    return s * math.expm1(s) - expm1_minus_argument(s)
