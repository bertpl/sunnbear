"""This module checks whether a test problem's function applies ``c`` in a given way, by evaluating the function.

`follows_declared_effect_of_c` checks the way that the formula's presentation declares. It uses `follows_curve_shifts`
for a `ShiftsXOrY`, whose shifts are declared exactly, and `follows_effect_of_c` for the other ways that can be checked.

`follows_effect_of_c` judges the way alone, not a declared amount: `follows_curve_shifts` checks the declared shifts of
a `ShiftsXOrY`.

For each way that the check judges, the derivative ``df/dc`` at ``c = 0`` takes a known form in terms of ``f`` and
``df/dx``:

- shifting x by ``s*c``: ``df/dc = -s*df/dx``;
- scaling x by a factor ``k(c)``: ``df/dc = k'(0)*x*df/dx``;
- shifting the function's value by ``s*c``: ``df/dc = s``;
- shifting x, but stretching it about an end of the function's domain where the shift would move that end toward the
  nearer bound of the interval: on each side of ``c = 0``, the 1-sided derivative has the form
  ``df/dc = (k1*x + k0)*df/dx``, for constants ``k1`` and ``k0`` per side.

For `ShiftsOrStretchesX`, the way that stretches x about an end of the domain, ``f`` generally has no derivative in
``c`` at ``c = 0``: the 2 sides of ``c = 0`` move x in different ways, a shift on one side and a stretch on the other,
or stretches about the 2 ends of the domain.

The check does not require that the 2 sides' derivatives differ, because on a narrow interval a stretch about a
distant end of the domain moves every x-value by nearly the same amount, as a shift does.

The check therefore also accepts `ShiftsOrStretchesX` for a function whose ``c`` only shifts or only scales x.

A formula whose ``c`` moves x may also multiply the function's values by a positive factor ``g(c)``, which moves no
root; the factor adds a term ``g'(0)*f`` to ``df/dc``.

The check runs in these steps:

- it estimates both derivatives at x-values across the interval. Each derivative gets a step size of its own, because no
  fixed step size suits every function: one with many waves needs a small step, and a flat one a large step;
- it leaves out the x-values at which a derivative is not accurate;
- it fits the constants of the way's form to the derivatives, with each residual relative to ``df/dc`` at its x-value: a
  function's values can span many orders of magnitude across its interval, as an exponential's do;
- it accepts the way if the form holds at every x-value.

The check returns None if too few x-values are left, as for a function that is flat almost everywhere.
"""

import math
from collections.abc import Callable

import numpy as np

from sunnbear._core.problems.core import CandidateTestProblem
from sunnbear._core.problems.presentation import (
    EffectOfC,
    OtherEffectOfC,
    ScalesX,
    ShiftsOrStretchesX,
    ShiftsSinePhase,
    ShiftsXOrY,
)

from .curve_shifts_check import follows_curve_shifts
from .presentations import presentation_of_shipped_formula

# _X_FRACTIONS places the x-values in the interval, away from its bounds and from its midpoint, where many functions
# have a root or an extremum.
_X_FRACTIONS = (0.13, 0.21, 0.29, 0.37, 0.43, 0.57, 0.63, 0.71, 0.79, 0.87)
# _MIN_X_VALUES is the smallest number of x-values with accurate derivatives that the check needs to decide. It exceeds
# the largest number of constants in a form, because a form with as many constants as x-values fits any derivatives.
_MIN_X_VALUES = 4
# _FIRST_STEP is the largest step of a derivative: in c, or in x as a fraction of the interval's width. Each later step
# is half the previous one, and there are at most _MAX_N_STEPS steps, the first one included. The last one is so small
# that a derivative is mostly rounding error there.
_FIRST_STEP = 1e-2
_MAX_N_STEPS = 44
# _MAX_ROUNDING_ERROR_ULPS bounds the rounding error of a difference of function values, in units in the last place of
# the difference's largest term. Each term is a function value times a fixed factor, such as 4 in a 1-sided difference.
_MAX_ROUNDING_ERROR_ULPS = 8
# _DERIVATIVE_RTOL is the largest estimated error, relative to the derivative, at which a derivative counts as accurate.
# It lies well below _RESIDUAL_RTOL, so that the errors of the derivatives alone cannot make the check reject a
# formula that applies c as declared.
_DERIVATIVE_RTOL = 1e-5
# _RESIDUAL_RTOL is the largest residual of the fit at an x-value, relative to df/dc there, that still counts as a fit.
_RESIDUAL_RTOL = 1e-4


# ==================================================================================================
#  Main API
# ==================================================================================================
def follows_declared_effect_of_c(candidate: CandidateTestProblem) -> bool | None:
    """Return whether `candidate`'s function applies ``c`` as the presentation of its formula declares.

    Returns:
        True or False, or None if the check can't judge the candidate. The result is always None for a `ShiftsSinePhase`
        or an `OtherEffectOfC`, because neither states a change of the function's values that could be compared with its
        values at ``c = 0``.
    """
    presentation = presentation_of_shipped_formula(candidate.formula)
    match presentation.effect_of_c:
        case ShiftsXOrY():
            # the declared shifts are known exactly, so the stricter check applies
            shifts = presentation.compute_curve_shifts_per_unit_of_c(candidate.id.param_values)
            return follows_curve_shifts(candidate, shifts)
        case ShiftsSinePhase() | OtherEffectOfC():
            return None
        case effect_of_c:
            return follows_effect_of_c(candidate, effect_of_c)


def follows_effect_of_c(candidate: CandidateTestProblem, effect_of_c: EffectOfC) -> bool | None:
    """Return whether `candidate`'s function applies ``c`` as `effect_of_c` says, judged across its interval.

    The check judges the way of `effect_of_c`, and ignores the amount of a shift that a `ShiftsXOrY` declares.

    Returns:
        True or False, or None if fewer than `_MIN_X_VALUES` x-values have accurate derivatives.

    Raises:
        ValueError: If `effect_of_c` is a way that the check does not judge: a `ShiftsXOrY` that shifts along both axes,
            a `ShiftsSinePhase` or an `OtherEffectOfC`.
    """
    # --- sides of c = 0 -------------------------
    match effect_of_c:
        case ShiftsXOrY(x_shift_per_unit_of_c=None) | ShiftsXOrY(y_shift_per_unit_of_c=None) | ScalesX():
            sides = (0,)
        case ShiftsOrStretchesX():
            # this way has no derivative in c at c = 0, so it takes 1 derivative per side of c = 0
            sides = (1, -1)
        case _:
            raise ValueError(f"follows_effect_of_c does not judge the way {effect_of_c!r}.")

    # --- derivatives at each x-value ------------
    rows = []
    for fraction in _X_FRACTIONS:
        x = candidate.a + fraction * (candidate.b - candidate.a)
        value_and_derivatives = _estimate_value_and_derivatives(candidate, x, sides)
        if value_and_derivatives is not None:
            rows.append((x, *value_and_derivatives))
    if len(rows) < _MIN_X_VALUES:
        return None

    # --- fit of the way's form, per side --------
    x, f, df_dx, *df_dc_per_side = (np.array(column) for column in zip(*rows, strict=True))
    return all(_is_fit(effect_of_c, x, f, df_dx, df_dc) for df_dc in df_dc_per_side)


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _is_fit(effect_of_c: EffectOfC, x: np.ndarray, f: np.ndarray, df_dx: np.ndarray, df_dc: np.ndarray) -> bool:
    """Return whether ``df/dc`` has the form of `effect_of_c` at every x-value, for 1 side of ``c = 0``."""
    match effect_of_c:
        case ShiftsXOrY(x_shift_per_unit_of_c=None):
            return _largest_residual([np.ones(len(x))], df_dc) <= _RESIDUAL_RTOL
        case ShiftsXOrY():
            terms_that_move_x = [df_dx]
        case ScalesX():
            terms_that_move_x = [x * df_dx]
        case _:
            terms_that_move_x = [x * df_dx, df_dx]

    # If the term in f alone explains df/dc, it is possible that c only multiplies the function's values. With that
    # term, the form of every way that moves x would then fit, so the terms that move x have to explain df/dc without
    # it.
    #
    # For a power of x, the term x*df/dx does explain df/dc, because scaling x and multiplying the values are the same
    # there.
    if _largest_residual([f], df_dc) <= _RESIDUAL_RTOL:
        terms = terms_that_move_x
    else:
        terms = [*terms_that_move_x, f]
    return _largest_residual(terms, df_dc) <= _RESIDUAL_RTOL


def _largest_residual(terms: list[np.ndarray], df_dc: np.ndarray) -> float:
    """Fit ``df/dc`` as a sum of `terms`, each times a constant, and return the largest residual, where each residual is
    relative to ``df/dc`` at its x-value."""
    # df_dc holds no 0, because `_estimate_derivative_at_0` never counts a derivative of 0 as accurate
    relative_terms = np.column_stack(terms) / df_dc[:, np.newaxis]
    # The terms can differ by more orders of magnitude than a float64 has digits, and the fit would then drop the
    # smaller ones, so each term is scaled to unit length.
    term_norms = np.linalg.norm(relative_terms, axis=0)
    scaled_terms = relative_terms / np.where(term_norms > 0.0, term_norms, 1.0)
    coefficients, *_ = np.linalg.lstsq(scaled_terms, np.ones(len(df_dc)), rcond=None)
    return float(np.max(np.abs(scaled_terms @ coefficients - 1.0)))


def _estimate_value_and_derivatives(
    candidate: CandidateTestProblem, x: float, sides: tuple[int, ...]
) -> tuple[float, ...] | None:
    """Return ``f``, ``df/dx`` and, for each of `sides`, ``df/dc``, all at `x` and ``c = 0``.

    The result is None if the function raises an error or has no finite value at this point, or if a derivative is not
    accurate.

    Args:
        sides: The sides of ``c = 0`` on which to estimate ``df/dc``, as `_estimate_derivative_at_0` takes them.
    """
    try:
        f = candidate.xc_fun(x, 0.0)
    except (ArithmeticError, ValueError):
        return None
    if not math.isfinite(f):
        return None
    df_dx = _estimate_derivative_at_0(
        lambda h: candidate.xc_fun(x + h, 0.0),
        side=0,
        value_at_0=f,
        first_step=_FIRST_STEP * (candidate.b - candidate.a),
        # rounding x + h and x - h changes each by at most half a unit in the last place
        compute_effect_of_x_rounding=lambda derivative: abs(derivative) * math.ulp(x),
    )
    if df_dx is None:
        return None
    df_dc_per_side = []
    for side in sides:
        df_dc = _estimate_derivative_at_0(
            lambda h: candidate.xc_fun(x, h),
            side=side,
            value_at_0=f,
            first_step=_FIRST_STEP,
            # the formula can round x more than once, such as in a shift and a stretch, so this bound is twice the one
            # for df/dx
            compute_effect_of_x_rounding=lambda _derivative: 2.0 * abs(df_dx) * math.ulp(x),
        )
        if df_dc is None:
            return None
        df_dc_per_side.append(df_dc)
    return f, df_dx, *df_dc_per_side


def _estimate_derivative_at_0(
    fun: Callable[[float], float],
    *,
    side: int,
    value_at_0: float,
    first_step: float,
    compute_effect_of_x_rounding: Callable[[float], float],
) -> float | None:
    """Return the derivative of `fun` at 0, or None if no step gives it to within a relative `_DERIVATIVE_RTOL`.

    With a large step, the derivative has a large truncation error; with a small step, it has a large rounding error. So
    the step is halved repeatedly, and the result is the derivative with the smallest estimated error, which is the
    sum of 2 parts:

    - the change of the derivative by the last halving, which estimates the truncation error;
    - a bound on the rounding error. Once this bound alone exceeds the smallest estimated error, the halving stops.

    Args:
        fun: The function of the step in x or in ``c``, where a step of 0 gives the point of the derivative.
        side: 0 for a central difference, or +1 or -1 for a 1-sided difference of 2nd order from that side.
        value_at_0: The value of `fun` at 0, which only a 1-sided difference uses.
        compute_effect_of_x_rounding: Takes the derivative at the current step, and returns the effect of rounding x on
            a difference of 2 values of `fun`. For a function with a great many waves, this effect is the largest
            rounding error.
    """
    best_derivative, smallest_error = math.nan, math.inf
    previous_derivative = math.nan
    h = first_step
    for _ in range(_MAX_N_STEPS):
        try:
            if side == 0:
                terms = (fun(h), -fun(-h))
            else:
                terms = (4.0 * side * fun(side * h), -side * fun(2 * side * h), -3.0 * side * value_at_0)
            derivative = sum(terms) / (2.0 * h)
        except (ArithmeticError, ValueError):
            derivative = math.nan

        # where the function has no finite value at this step or at the previous one, the error is unknown
        if math.isfinite(derivative) and math.isfinite(previous_derivative):
            max_difference_error = _MAX_ROUNDING_ERROR_ULPS * math.ulp(max(abs(term) for term in terms))
            rounding_error = (max_difference_error + compute_effect_of_x_rounding(derivative)) / h
            error = abs(derivative - previous_derivative) + rounding_error
            if error < smallest_error:
                best_derivative, smallest_error = derivative, error
            elif rounding_error > smallest_error:
                # the rounding error grows as the step shrinks, so no smaller step gives a smaller error
                break
        previous_derivative = derivative
        h *= 0.5

    if smallest_error <= _DERIVATIVE_RTOL * abs(best_derivative):
        return best_derivative
    else:
        return None
