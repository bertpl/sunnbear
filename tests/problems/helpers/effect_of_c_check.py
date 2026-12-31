"""`follows_effect_of_c` checks, by evaluating a test problem's function, whether it applies ``c`` in a given way.

The check judges the way alone, not a declared amount: `follows_curve_shifts` checks the declared shifts of a
`ShiftsXOrY`.

For each way that the check judges, the derivative ``df/dc`` at ``c = 0``, or, where ``f`` has no derivative in ``c`` at
``c = 0``, each of its 1-sided derivatives, takes a known form in terms of ``f`` and ``df/dx``:

- shifting x by ``s*c``: ``df/dc = -s*df/dx``;
- scaling x by a factor ``k(c)``: ``df/dc = k'(0)*x*df/dx``;
- shifting the function's value by ``s*c``: ``df/dc = s``;
- shifting x, but stretching it about an end of the function's domain where the shift would move that end toward the
  nearer bound of the interval: on each side of ``c = 0``, the 1-sided derivative has the form
  ``df/dc = (k1*x + k0)*df/dx``, for constants ``k1`` and ``k0`` per side.

For this last way, ``f`` generally has no derivative in ``c`` at ``c = 0``: the 2 sides of ``c = 0`` move x in different
ways, a shift on one side and a stretch on the other, or stretches about the 2 ends of the domain.

The check does not require that the 2 sides' derivatives differ, because on a narrow interval a stretch about a
distant end of the domain moves every x-value by nearly the same amount, as a shift does. So the check also
accepts `ShiftsOrStretchesX` for a function whose ``c`` only shifts or only scales x.

A formula whose ``c`` moves x may also multiply the function's values by a positive factor ``g(c)``, which moves no
root; the factor adds a term ``g'(0)*f`` to ``df/dc``.

The check runs in these steps:

- it estimates the derivatives at ``c = 0``, at x-values across the interval, by central differences; for
  `ShiftsOrStretchesX`, it estimates ``df/dc`` by a 1-sided difference of 2nd order on each side of
  ``c = 0``;
- it fits the coefficients of the way's form of ``df/dc`` to the differences, weighting each x-value by the inverse of
  its difference in c: a function's values can span many orders of magnitude across its interval, as an exponential's
  do, so each residual must count relative to the difference at its x-value;
- it accepts the way when every residual, relative to its difference in c, stays within `_RESIDUAL_RTOL`.

The check repeats this procedure with the step sizes of its differences multiplied by each pair of scales in
`_STEP_SCALE_PAIRS`: the first scale for the step in x, the second for the step in c. It accepts the way at the first
pair with which the procedure accepts it.

A function with a structure finer than the largest step sizes, such as a ripple or a tooth, gives differences that the
way's form cannot fit at those step sizes, but can at smaller ones.

A function with a great many waves on its interval needs a small step in x beside a large step in c:

- the step in x must be small compared with a wave;
- the step in c must be larger, because a step in c as small as the one in x would move the waves so little that the
  resulting difference would be lost in rounding.

A function whose ``c`` stretches x strongly, for example because the root lies extremely close to an end of the domain,
needs a small step in c beside a large step in x:

- the step in c must be small compared with the root's distance to that end, because a larger step changes the stretch
  too much for a difference to estimate the derivative;
- the step in x must be larger, because over a step in x as small as the one in c, the function would change so little
  that the resulting difference would be lost in rounding.

If no pair of scales decides, the check returns None. A pair of scales decides nothing in the following cases:

- too few x-values give a difference well above float64 rounding error, as for a flat function or one whose values are
  very large;
- the way shifts x, and the step in c is not well above the float64 spacing of x at the interval's bounds, as on an
  extremely wide interval: the rounding of ``x - c`` then distorts the difference in c;
- the way does not fit, and halving the step sizes does not halve the differences: the steps are then too coarse for
  the function, as on an interval with 2^30 waves, where no step is both small compared with a wave and well above the
  float64 rounding;
- the way does not fit, but halving the step sizes makes the residuals much smaller or much larger. If the way is
  wrong, halving them leaves the residuals at about the same size, so a large change has another cause:

  - the truncation error of the differences, which shrinks with the steps;
  - the function's rounding error, which makes up a larger share of a smaller difference.
"""

import math
from dataclasses import dataclass

import numpy as np

from sunnbear._core.problems.core import CandidateTestProblem
from sunnbear._core.problems.presentation import EffectOfC, ScalesX, ShiftsOrStretchesX, ShiftsXOrY

# _X_FRACTIONS places the x-values in the interval, away from its bounds and from its midpoint, where many functions
# have a root or an extremum.
_X_FRACTIONS = (0.13, 0.21, 0.29, 0.37, 0.43, 0.57, 0.63, 0.71, 0.79, 0.87)
# _X_STEP_FRACTION is the step in x of a central difference, as a fraction of the interval's width.
_X_STEP_FRACTION = 1e-6
# _C_STEP is the step in c of a difference. It is large enough that rounding in the function's evaluation stays far
# below _RESIDUAL_RTOL also where c moves x only by c/n^2 at a degree n above 1000, and small enough that the
# differences' truncation error does too.
_C_STEP = 1e-4
# _RESIDUAL_RTOL is the largest residual of the fit at an x-value, relative to the difference in c there, that still
# counts as a fit.
_RESIDUAL_RTOL = 1e-4
# _MIN_SIGNIFICANT_ULPS is the smallest difference, in float64 units of the largest function value in the difference,
# that a difference must reach to count.
# A residual contains the rounding errors of the function values in 2 differences. Each difference multiplies its
# function values by fixed factors, whose absolute values add up to 8 in a 1-sided difference in c, and to 2 in the
# difference in x.
# So with an error of 1 unit in each value, the rounding errors add up to at most _RESIDUAL_RTOL times any difference
# that counts.
# For a way that shifts x, a pair decides only if its step in c is also at least _MIN_SIGNIFICANT_ULPS times the float64
# spacing at the interval's bound with the larger absolute value.
_MIN_SIGNIFICANT_ULPS = (8 + 2) / _RESIDUAL_RTOL
# _MIN_X_VALUES is the smallest number of x-values with significant differences that the check needs to decide.
_MIN_X_VALUES = 4
# _HALF_STEP_RTOL is the largest relative deviation, between a difference and twice the difference at halved step sizes,
# at which halving the step sizes still counts as halving the differences. Above it, the steps are too coarse to reject
# a way. For a smooth function, the deviation is far smaller.
_HALF_STEP_RTOL = 1e-2
# The check counts a way as wrong only if halving the step sizes changes the largest residual by at most a factor of
# _MAX_RESIDUAL_CHANGE_FACTOR, up or down. This factor is well below 4, by which the truncation error of the 2nd-order
# differences shrinks.
_MAX_RESIDUAL_CHANGE_FACTOR = 2.0
# Each entry of _STEP_SCALE_PAIRS holds the factors of _X_STEP_FRACTION and of _C_STEP for 1 pass of the check. The
# module docstring explains why a pair's 2 factors can differ.
# The factor for x in (10.0, 1e-2) is 10, not 1, because with 1 the 2 steps would be equal on an interval of width 1.
# For a function whose c shifts x by c, the differences in x and in c would then be equal up to their sign, so the check
# would accept the shift even where the steps are too large to estimate the function's derivatives.
_STEP_SCALE_PAIRS = ((1.0, 1.0), (1e-2, 1e-2), (1e-4, 1e-4), (1e-3, 1.0), (10.0, 1e-2))


@dataclass(frozen=True, kw_only=True)
class _Differences:
    """An instance holds the differences in x and in c of a test problem's function, at 1 pair of step sizes.

    Attributes:
        x: The x-values.
        f: The function's value at each x-value, at ``c = 0``.
        in_x: The difference in x at each x-value.
        in_c_per_side: The difference in c at each x-value, for each side of ``c = 0``.
    """

    x: np.ndarray
    f: np.ndarray
    in_x: np.ndarray
    in_c_per_side: list[np.ndarray]

    def compute_largest_residual_per_side(self, effect_of_c: EffectOfC) -> list[float]:
        """Return the largest residual of the fit to the form of `effect_of_c`, for each side of ``c = 0``."""
        return [
            _largest_residual(effect_of_c, self.x, self.f, self.in_x, difference_c)
            for difference_c in self.in_c_per_side
        ]


def follows_effect_of_c(candidate: CandidateTestProblem, effect_of_c: EffectOfC) -> bool | None:
    """Return whether `candidate`'s function applies ``c`` as `effect_of_c` says, judged across its interval.

    The check judges the way of `effect_of_c`, and ignores the amount of a shift that a `ShiftsXOrY` declares.

    Returns:
        True if, at any pair in `_STEP_SCALE_PAIRS`, every residual stays within `_RESIDUAL_RTOL`. Otherwise:

        - False if at least 1 pair decides;
        - None if no pair decides; the module docstring lists the cases in which a pair decides
          nothing.

    Raises:
        ValueError: If `effect_of_c` is a way that the check does not judge: a `ShiftsXOrY` that shifts along both axes,
            a `ShiftsSinePhase` or an `OtherEffectOfC`.
    """
    is_decided = False
    for x_step_scale, c_step_scale in _STEP_SCALE_PAIRS:
        result = _follows_effect_of_c_at_step_scales(candidate, effect_of_c, x_step_scale, c_step_scale)
        if result is True:
            return True
        elif result is False:
            is_decided = True
    if is_decided:
        return False
    else:
        return None


def _follows_effect_of_c_at_step_scales(
    candidate: CandidateTestProblem, effect_of_c: EffectOfC, x_step_scale: float, c_step_scale: float
) -> bool | None:
    """Return the check's verdict with its steps scaled by `x_step_scale` and `c_step_scale`, or None if it cannot
    decide."""
    # --- differences at each x-value ------------
    # `ShiftsOrStretchesX` has no derivative in c at c = 0, so it takes 1 difference per side of c = 0
    if isinstance(effect_of_c, ShiftsOrStretchesX):
        sides = (1, -1)
    else:
        sides = (0,)
    a, b = candidate.a, candidate.b
    h_x = x_step_scale * _X_STEP_FRACTION * (b - a)
    h_c = c_step_scale * _C_STEP
    match effect_of_c:
        case ShiftsXOrY(y_shift_per_unit_of_c=None) | ShiftsOrStretchesX():
            if h_c < _MIN_SIGNIFICANT_ULPS * math.ulp(max(abs(a), abs(b))):
                return None
    rows = []
    for fraction in _X_FRACTIONS:
        x = a + fraction * (b - a)
        try:
            f = candidate.xc_fun(x, 0.0)
            differences_c = [_difference_in_c(candidate, x, f, h_c, side) for side in sides]
            difference_x = _significant_difference(
                (1.0, -1.0), (candidate.xc_fun(x + h_x, 0.0), candidate.xc_fun(x - h_x, 0.0))
            )
        except (ArithmeticError, ValueError):
            continue
        if math.isfinite(f) and difference_x is not None and None not in differences_c:
            rows.append((x, f, difference_x, *differences_c))
    if len(rows) < _MIN_X_VALUES:
        return None

    # --- fit of the way's form, per side --------
    x, f, difference_x, *differences_c = (np.array(column) for column in zip(*rows, strict=True))
    differences = _Differences(x=x, f=f, in_x=difference_x, in_c_per_side=differences_c)
    largest_residual_per_side = differences.compute_largest_residual_per_side(effect_of_c)
    if max(largest_residual_per_side) <= _RESIDUAL_RTOL:
        return True

    # --- the same fit at halved step sizes ------
    half_step_differences = _differences_at_half_steps(candidate, differences, h_x=h_x, h_c=h_c, sides=sides)
    if _is_misfit_confirmed_by_half_steps(effect_of_c, half_step_differences, largest_residual_per_side):
        return False
    else:
        return None


def _differences_at_half_steps(
    candidate: CandidateTestProblem, differences: "_Differences", *, h_x: float, h_c: float, sides: tuple[int, ...]
) -> "_Differences | None":
    """Return the differences with the step sizes `h_x` and `h_c` of `differences` halved.

    The result is None where the steps are too coarse: at some x-value, halving them does not halve a difference to
    within a relative `_HALF_STEP_RTOL`, or leaves a difference in c that is not significant.
    """
    rows = []
    for i, x_value in enumerate(differences.x):
        half_step_difference_x = candidate.xc_fun(x_value + 0.5 * h_x, 0.0) - candidate.xc_fun(x_value - 0.5 * h_x, 0.0)
        half_step_differences_c = [
            _difference_in_c(candidate, x_value, differences.f[i], 0.5 * h_c, side) for side in sides
        ]
        row = (half_step_difference_x, *half_step_differences_c)
        for difference, half_step_difference in zip(
            (differences.in_x[i], *(difference_c[i] for difference_c in differences.in_c_per_side)), row, strict=True
        ):
            if half_step_difference is None or abs(2.0 * half_step_difference - difference) > _HALF_STEP_RTOL * abs(
                difference
            ):
                return None
        rows.append(row)
    half_step_difference_x, *half_step_differences_c = (np.array(column) for column in zip(*rows, strict=True))
    return _Differences(
        x=differences.x, f=differences.f, in_x=half_step_difference_x, in_c_per_side=half_step_differences_c
    )


def _is_misfit_confirmed_by_half_steps(
    effect_of_c: EffectOfC, half_step_differences: "_Differences | None", largest_residual_per_side: list[float]
) -> bool:
    """Return whether, on some side of ``c = 0``, the largest residual exceeds `_RESIDUAL_RTOL` and is about as large at
    halved step sizes.

    The result is False if `half_step_differences` is None, because the steps are then too coarse to tell.
    """
    if half_step_differences is None:
        return False
    half_step_residual_per_side = half_step_differences.compute_largest_residual_per_side(effect_of_c)
    for residual, half_step_residual in zip(largest_residual_per_side, half_step_residual_per_side, strict=True):
        min_similar_residual = residual / _MAX_RESIDUAL_CHANGE_FACTOR
        max_similar_residual = residual * _MAX_RESIDUAL_CHANGE_FACTOR
        if residual > _RESIDUAL_RTOL and min_similar_residual <= half_step_residual <= max_similar_residual:
            return True
    return False


def _difference_in_c(candidate: CandidateTestProblem, x: float, f: float, h_c: float, side: int) -> float | None:
    """Return about ``2*h_c`` times ``df/dc`` at ``c = 0``, or None where the difference is not significant.

    A `side` of 0 takes the central difference ``f(x, h_c) - f(x, -h_c)``; a side of +1 or -1 takes the 1-sided
    difference of 2nd order from that side, ``side*(-3*f(x, 0) + 4*f(x, side*h_c) - f(x, 2*side*h_c))``.
    """
    if side == 0:
        return _significant_difference((1.0, -1.0), (candidate.xc_fun(x, h_c), candidate.xc_fun(x, -h_c)))
    else:
        return _significant_difference(
            (-3.0 * side, 4.0 * side, -1.0 * side),
            (f, candidate.xc_fun(x, side * h_c), candidate.xc_fun(x, 2 * side * h_c)),
        )


def _largest_residual(
    effect_of_c: EffectOfC, x: np.ndarray, f: np.ndarray, difference_x: np.ndarray, difference_c: np.ndarray
) -> float:
    """Fit the form of `effect_of_c`'s ``df/dc`` to the differences in c, and return the largest residual, where each
    residual is relative to the difference in c at its x-value.

    For a way that moves x, the result is infinite if the fitted terms that move x are not significant.

    For `ShiftsOrStretchesX`, the form is the one that holds on 1 side of ``c = 0``.
    """
    match effect_of_c:
        case ShiftsXOrY(x_shift_per_unit_of_c=None):
            terms = np.ones((len(x), 1))
            n_x_terms = 0
        case ShiftsXOrY(y_shift_per_unit_of_c=None):
            terms = np.column_stack([difference_x, f])
            n_x_terms = 1
        case ScalesX():
            terms = np.column_stack([x * difference_x, f])
            n_x_terms = 1
        case ShiftsOrStretchesX():
            terms = np.column_stack([x * difference_x, difference_x, f])
            n_x_terms = 2
        case _:
            raise ValueError(f"follows_effect_of_c does not judge the way {effect_of_c!r}.")
    weights = 1.0 / np.abs(difference_c)
    coefficients, *_ = np.linalg.lstsq(terms * weights[:, np.newaxis], difference_c * weights, rcond=None)
    largest_residual = float(np.max(np.abs(terms @ coefficients - difference_c) * weights))

    # without this check, a function that c only multiplies by a factor g(c) would fit the form of a way that moves x,
    # with a coefficient of 0 on the terms that move x
    if n_x_terms == 0:
        has_x_term_where_needed = True
    else:
        fitted_x_terms = terms[:, :n_x_terms] @ coefficients[:n_x_terms]
        has_x_term_where_needed = bool(np.max(np.abs(fitted_x_terms) * weights) > _RESIDUAL_RTOL)
    if has_x_term_where_needed:
        return largest_residual
    else:
        return math.inf


def _significant_difference(weights: tuple[float, ...], values: tuple[float, ...]) -> float | None:
    """Return the sum of `values` weighted by `weights`, or None where that sum is not finite or not well above the
    float64 rounding of the largest of `values`.

    The difference is not divided by its step: the steps are the same at every x-value, so they only scale the fit's
    coefficients.
    """
    difference = sum(weight * value for weight, value in zip(weights, values, strict=True))
    min_significant_difference = _MIN_SIGNIFICANT_ULPS * math.ulp(max(abs(value) for value in values))
    if math.isfinite(difference) and abs(difference) > min_significant_difference:
        return difference
    else:
        return None
