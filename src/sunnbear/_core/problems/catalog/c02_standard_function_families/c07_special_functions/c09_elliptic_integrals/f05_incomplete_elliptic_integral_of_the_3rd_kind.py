"""This formula is the incomplete elliptic integral of the 3rd kind minus its value at the root."""

import math

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    LOWEST_ABS_FUNCTION_VALUE,
    incomplete_elliptic_integral_third_kind_difference,
    offset_from_root,
)

# Below `_LOWEST_M1` and above `_HIGHEST_N1`, `incomplete_elliptic_integral_third_kind_difference` returns NaN.
_LOWEST_M1 = 1e-300
_HIGHEST_N1 = 1e300
# The steps at the odd multiples of pi/2 are about ``sqrt(n1)`` wide. At `_LOWEST_N1`, the width is 1e-15, about 5
# times the distance between 2 floats at pi/2. A step that lies between 2 floats would be a jump in float64.
_LOWEST_N1 = 1e-30
# `incomplete_elliptic_integral_third_kind_difference` also returns NaN for a root, or an offset from the root, above
# 2^50 in magnitude.
#
# `d1`, `d2` and `abs(d)` are at most `_HIGHEST_DISTANCE`, which keeps the root below 2^50. This limit also keeps the
# offset at or below 2^50 for every `c` that leaves the root in the interval, because the offset is then at most
# `d1 + d2`.
_HIGHEST_DISTANCE = 2.0**49


class IncompleteEllipticIntegralOfTheThirdKindParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `IncompleteEllipticIntegralOfTheThirdKind`."""

    K_IS_0_OR_1 = r"$\param{k}$ is 0 or 1"
    M1_IS_IN_RANGE = (
        r"$10^{-300} \le \param{m1} < 1$, because a float loses digits a little below $10^{-300}$, and at "
        r"$\param{m1} = 1$, $\fn{\Pi}$ is an elementary function"
    )
    N1_IS_IN_RANGE = (
        r"$10^{-30} \le \param{n1} \le 10^{300}$, because a step at an odd multiple of $\frac{\pi}{2}$ is about "
        r"$\sqrt{\param{n1}}$ wide, and a narrower step would lie between 2 floats; a little above $10^{300}$, a float "
        r"overflows, and at $\param{n1} = 0$ and below it, $\fn{\Pi}$ has poles"
    )
    DISTANCES_ARE_POSITIVE_AND_NOT_ROUNDED_AWAY = (
        r"$\param{d1} > 0$ and $\param{d2} > 0$, and neither is so small that its bound is rounded to the root"
    )
    D_AND_DISTANCES_ARE_NOT_TOO_LARGE = (
        r"$|\param{d}|$, $\param{d1}$ and $\param{d2}$ are at most $2^{49}$, so that $|\x - \c|$ stays small enough to "
        r"compute its offset from the nearest step precisely"
    )
    VALUES_AT_BOUNDS_ARE_SQUARABLE = (
        r"$|f| \ge 10^{-150}$ at both bounds, for $\c = 0$, because some solvers square the function's values"
    )


class IncompleteEllipticIntegralOfTheThirdKind(Formula):
    """`IncompleteEllipticIntegralOfTheThirdKind` is ``Pi(x - c) - Pi(r)`` on the interval ``[r - d1, r + d2]``.

    ``Pi(x)`` is the integral of ``1/((1 - n*sin(t)^2)*sqrt(1 - m*sin(t)^2))`` over ``t`` from 0 to ``x``, with the
    parameters ``n = 1 - n1`` and ``m = 1 - m1``.

    ``Pi`` always rises, by the same amount over each period ``pi`` of its integrand. It is a staircase with 2 kinds of
    steps:

    - for ``m1`` or ``n1`` close to 0, it has a steep step at each odd multiple of ``pi/2``, where its slope is
      ``1/(n1*sqrt(m1))``;
    - for ``n1`` far above 1, it has a step at each multiple of ``pi``, where its slope is 1. Beside that step, the
      slope falls to about ``1/n1``.

    The parameters are:

    - ``k`` picks the root's reference point: ``k = 0`` picks 0, and ``k = 1`` picks ``pi/2``. These 2 points are
      enough, because ``Pi(r + offset) - Pi(r)`` stays the same when ``r`` moves by ``pi``.
    - ``m1`` and ``n1`` are the complements of ``m`` and ``n``: ``m1`` from 1e-300 to below 1, and ``n1`` from 1e-30 to
      1e300. The formula takes them, not ``m`` and ``n``, because a float64 below 1 cannot come closer to 1 than about
      1e-16.
    - ``d`` is the root's offset from its reference point, at ``c = 0``: ``r = k*pi/2 + d``.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    Every interval holds 1 root, because ``Pi`` always rises.

    A tuple is valid only when ``|f|`` is at least `LOWEST_ABS_FUNCTION_VALUE` at both bounds. For an extremely large
    ``n1``, ``Pi`` rises by less than `LOWEST_ABS_FUNCTION_VALUE` between 2 steps.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``Pi(r + offset) - Pi(r)`` with `incomplete_elliptic_integral_third_kind_difference`, where
    ``offset = x - c - r``. That function integrates from ``r`` to ``r + offset``. The integrand is positive, so nothing
    cancels next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §19.2(ii), equation 19.2.7 for the definition, where
          ``alpha^2`` is ``n``, and the modulus is ``sqrt(m)``. https://dlmf.nist.gov/19.2
    """

    number = (2, 7, 9, 5)
    name = "Incomplete elliptic integral of the 3rd kind"
    stable_id = "j93s1fla"
    param_names = ("k", "m1", "n1", "d", "d1", "d2")
    param_conditions = (IncompleteEllipticIntegralOfTheThirdKindParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, m1: float, n1: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``Pi(r + offset) - Pi(r)`` at ``r = k*pi/2 + d`` and ``offset = x - c - r``."""
        r = 0.5 * math.pi * k + d
        return incomplete_elliptic_integral_third_kind_difference(offset_from_root(x, c, r), r, m1, n1)

    def interval_bounds(self, k: float, m1: float, n1: float, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``, with ``r = k*pi/2 + d``."""
        r = 0.5 * math.pi * k + d
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes, which differ in where the root lies and in the number of steps in the interval.

        - On a step: ``k = 1`` and ``d = 0``, with ``m1`` from 1 down to 10^-300 and ``n1`` from 1 down to 10^-30.
          The step gets steeper, and
          the test problems harder, as either of them falls. The float next to ``pi/2`` lies about 6e-17 left of the
          middle of the step, so for ``m1`` below about 1e-33, most of the step's rise lies right of the root.
        - Halfway between 2 steps: ``k = 0`` and ``d = 0``, with the same values of ``m1`` and ``n1``.
        - Next to a step: ``k = 1``, with ``d`` from 2^-30 to 1.
        - On a step at 0: ``k = 0`` and ``d = 0``, with ``n1`` from 10^5 to 10^300.
        - Many steps: ``k = 1`` and ``d = 0``, with ``n1`` from 10^-12 to 10^12, and ``d2`` from 2^4 to 2^30, so that
          the interval ranges from 5 to about 3*10^8 periods.

        In every recipe except the one with many steps, both bounds lie at a distance of 1/8 to 8 from the root, so that
        the interval ranges from part of a period to 5 periods.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("k", 1.0, 1.0, 1.0),
                    ParamAxis("m1", -300.0, 0.0, 5.0, ParamNotation.POW10),
                    ParamAxis("n1", -30.0, 0.0, 1.0, ParamNotation.POW10),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -3.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -3.0, 3.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary="The root lies on a step, up to extremely steep steps. Steeper steps are harder.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("k", 0.0, 0.0, 1.0),
                    ParamAxis("m1", -300.0, 0.0, 10.0, ParamNotation.POW10),
                    ParamAxis("n1", -30.0, 0.0, 1.0, ParamNotation.POW10),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -3.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -3.0, 3.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=50,
                summary=(
                    "The root lies halfway between 2 steps, where the function is flattest. These test problems are "
                    "easy."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("k", 1.0, 1.0, 1.0),
                    ParamAxis("m1", -300.0, 0.0, 5.0, ParamNotation.POW10),
                    ParamAxis("n1", -30.0, 0.0, 1.0, ParamNotation.POW10),
                    ParamAxis("d", -30.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d1", -3.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -3.0, 3.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The root lies right of a step, from next to it to the flat stretch beyond. The closer to the "
                    "step, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("k", 0.0, 0.0, 1.0),
                    ParamAxis("m1", -300.0, 0.0, 5.0, ParamNotation.POW10),
                    ParamAxis("n1", 5.0, 300.0, 5.0, ParamNotation.POW10),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -3.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -3.0, 3.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=90,
                summary=(
                    r"The parameter $n$ is far below 0, which gives steps at the multiples of $\pi$. The root lies in "
                    "the middle of such a step. The steeper the step, the harder the test problems, until the "
                    "difficulty levels off."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("k", 1.0, 1.0, 1.0),
                    ParamAxis("m1", -300.0, 0.0, 5.0, ParamNotation.POW10),
                    ParamAxis("n1", -12.0, 12.0, 1.0, ParamNotation.POW10),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -3.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 4.0, 30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The interval holds from a few to extremely many steps. The root lies on a step, or halfway "
                    "between 2 steps. With even more steps, the function is too close to a straight line for a "
                    "valid test problem."
                ),
            ),
        )

    def check_param_tuple_validity(
        self, k: float, m1: float, n1: float, d: float, d1: float, d2: float
    ) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = IncompleteEllipticIntegralOfTheThirdKindParamConditions
        if k not in (0.0, 1.0):
            return ParamTupleValidity.new_invalid(conditions.K_IS_0_OR_1)
        elif not _LOWEST_M1 <= m1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.M1_IS_IN_RANGE)
        elif not _LOWEST_N1 <= n1 <= _HIGHEST_N1:
            return ParamTupleValidity.new_invalid(conditions.N1_IS_IN_RANGE)

        r = 0.5 * math.pi * k + d
        lower_bound, upper_bound = self.interval_bounds(k, m1, n1, d, d1, d2)
        if not lower_bound < r < upper_bound:
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE_AND_NOT_ROUNDED_AWAY)
        elif not max(abs(d), d1, d2) <= _HIGHEST_DISTANCE:
            return ParamTupleValidity.new_invalid(conditions.D_AND_DISTANCES_ARE_NOT_TOO_LARGE)

        for bound in (lower_bound, upper_bound):
            abs_value = abs(self.parametrized_fun(bound, 0.0, k, m1, n1, d, d1, d2))
            if not abs_value >= LOWEST_ABS_FUNCTION_VALUE:
                return ParamTupleValidity.new_invalid(conditions.VALUES_AT_BOUNDS_ARE_SQUARABLE)
        return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(
            params={"k": 0.0, "m1": 0.25, "n1": 0.5, "d": 0.0, "d1": 1.0, "d2": 4.0}, x=0.0, c=0.0, expected=0.0
        ),
        FormulaTestCase.value(
            params={"k": 0.0, "m1": 0.25, "n1": 0.5, "d": 0.5, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.5, expected=0.0
        ),
        # Pi(1)
        FormulaTestCase.value(
            params={"k": 0.0, "m1": 0.25, "n1": 0.5, "d": 0.0, "d1": 1.0, "d2": 4.0},
            x=1.0,
            c=0.0,
            expected=1.3686744220273932,
            rtol=1e-14,
        ),
        # Pi(pi) is 2*Pi(pi/2), and Pi(pi/2) = E(m)/(1 - m) for n = m, with E the complete elliptic integral of the 2nd
        # kind; for m = 1/2, that gives 4*E(1/2)
        FormulaTestCase.value(
            params={"k": 0.0, "m1": 0.5, "n1": 0.5, "d": 0.0, "d1": 1.0, "d2": 4.0},
            x=math.pi,
            c=0.0,
            expected=5.402575524190702,
            rtol=1e-14,
        ),
        # Pi(pi/2 - 0.875) - Pi(pi/2 + 0.125), across a steep step
        FormulaTestCase.value(
            params={"k": 1.0, "m1": 0.0625, "n1": 0.125, "d": 0.125, "d1": 1.0, "d2": 4.0},
            x=0.5 * math.pi - 0.875,
            c=0.0,
            expected=-13.85498844006038,
            rtol=1e-14,
        ),
        # Pi(0.5) for n = -99, on a step at 0
        FormulaTestCase.value(
            params={"k": 0.0, "m1": 0.25, "n1": 100.0, "d": 0.0, "d1": 1.0, "d2": 4.0},
            x=0.5,
            c=0.0,
            expected=0.14042714629522388,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"k": 0.5, "m1": 0.25, "n1": 0.5, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 1e-301, "n1": 0.5, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 1.0, "n1": 0.5, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 0.25, "n1": 1e-31, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 0.25, "n1": 1e301, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 0.25, "n1": 0.5, "d": -(2.0**50), "d1": 1.0, "d2": 1.0}),
        # the root on a bound
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 0.25, "n1": 0.5, "d": 0.0, "d1": 0.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 0.25, "n1": 0.5, "d": 0.0, "d1": 1.0, "d2": 0.0}),
        # the lower bound rounded to the root
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 0.25, "n1": 0.5, "d": 0.0, "d1": 2.0**-60, "d2": 1.0}),
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 0.25, "n1": 0.5, "d": 0.0, "d1": 2.0**50, "d2": 1.0}),
        FormulaTestCase.invalid(params={"k": 1.0, "m1": 0.25, "n1": 0.5, "d": 0.0, "d1": 1.0, "d2": 2.0**50}),
        # |f| is below 10^-150 at both bounds
        FormulaTestCase.invalid(params={"k": 0.0, "m1": 0.25, "n1": 1e300, "d": 0.5, "d1": 0.25, "d2": 0.25}),
        FormulaTestCase.interval_bounds(
            params={"k": 1.0, "m1": 0.25, "n1": 0.5, "d": 0.5, "d1": 1.0, "d2": 4.0},
            expected=(0.5 * math.pi - 0.5, 0.5 * math.pi + 4.5),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class IncompleteEllipticIntegralOfTheThirdKindPresentation(
    FormulaPresentation, formula=IncompleteEllipticIntegralOfTheThirdKind
):
    """This class declares what a reader sees of `IncompleteEllipticIntegralOfTheThirdKind`."""

    param_presentations = (
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning=r"The root's reference point: $\x = 0$ for $\param{k} = 0$, and "
            r"$\x = \frac{\pi}{2}$ for $\param{k} = 1$.",
        ),
        ParamPresentation(
            "m1",
            latex_symbol="m_1",
            meaning=r"The complement $1 - m$ of the usual parameter $m$ of the integral. The closer $1 - m$ is to 0, "
            r"the steeper the steps at the odd multiples of $\frac{\pi}{2}$.",
        ),
        ParamPresentation(
            "n1",
            latex_symbol="n_1",
            meaning=r"The complement $1 - n$ of the usual parameter $n$ of the integral. Close to 0, it makes the "
            r"steps at the odd multiples of $\frac{\pi}{2}$ steeper still. Far above 1, so with $n$ far below 0, it "
            r"gives steps at the multiples of $\pi$.",
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The root's offset from the reference point that $\param{k}$ picks, at $\c = 0$.",
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = (
        (
            r"\fn{\Pi}(\x)",
            r"\int_0^{\x} \frac{1}{\left(\cos^2(t) + \param{n1} \sin^2(t)\right) "
            r"\sqrt{\cos^2(t) + \param{m1} \sin^2(t)}} \, dt",
        ),
        (r"\tmp{r}", r"\frac{\param{k} \pi}{2} + \param{d}"),
    )
    expression = r"\fn{\Pi}(\x - \c) - \fn{\Pi}(\tmp{r})"
    interval = (
        r"\left[\frac{\param{k} \pi}{2} + \param{d} - \param{d1}, "
        r"\frac{\param{k} \pi}{2} + \param{d} + \param{d2}\right]"
    )
    summary = (
        "The incomplete elliptic integral of the 3rd kind minus a level, with 1 root: on a steep step of the "
        "staircase that this function forms, next to a step, or halfway between 2 steps."
    )
    notes = (
        r"$\fn{\Pi}$ is the incomplete elliptic integral of the 3rd kind with the parameters $n = 1 - \param{n1}$ and "
        r"$m = 1 - \param{m1}$, whose integrand is usually written as "
        r"$\frac{1}{\left(1 - n \sin^2(t)\right) \sqrt{1 - m \sin^2(t)}}$.",
        r"For $\param{m1}$ or $\param{n1}$ close to 0, $\fn{\Pi}$ has a step at each odd multiple of $\frac{\pi}{2}$, "
        r"where its slope is $\frac{1}{\param{n1} \sqrt{\param{m1}}}$. For $\param{n1}$ far above 1, it has a step at "
        r"each multiple of $\pi$, where its slope is 1.",
        r"A float can't hold $\frac{\pi}{2}$ exactly, so for $\param{k} = 1$ and $\param{d} = 0$, the root lies about "
        r"$6 \cdot 10^{-17}$ left of the middle of the step. For $\param{m1}$ below about $10^{-33}$, "
        "the step is narrower than that distance, so most of its rise lies right of the root.",
        root_moves_by_c_note(r"\tmp{r}"),
        offset_from_root_note(r"\tmp{r}"),
        r"The formula computes $f$ as the integral from $\tmp{r}$ to $\tmp{r} + \Delta$. The integrand is positive, so "
        r"nothing cancels, and $f$ keeps full precision next to the root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
