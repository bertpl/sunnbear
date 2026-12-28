"""This formula is the incomplete elliptic integral of the 1st kind minus its value at the root."""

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
    incomplete_elliptic_integral_first_kind_difference,
    offset_from_root,
)

# `incomplete_elliptic_integral_first_kind_difference` is verified for `m1` from this value up.
_LOWEST_M1 = 1e-300


class IncompleteEllipticIntegralOfTheFirstKindParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `IncompleteEllipticIntegralOfTheFirstKind`."""

    M1_IS_IN_RANGE = (
        r"$10^{-300} \le \param{m1} < 1$, because a float loses digits a little below $10^{-300}$, and at "
        r"$\param{m1} = 1$, $\fn{F}$ is a straight line"
    )
    N_IS_0_OR_1 = r"$\param{n}$ is 0 or 1"
    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$"


class IncompleteEllipticIntegralOfTheFirstKind(Formula):
    """`IncompleteEllipticIntegralOfTheFirstKind` is ``F(x - c) - F(r)`` on the interval ``[r - d1, r + d2]``.

    ``F(x)`` is the integral of ``1/sqrt(1 - m*sin(t)^2)`` over ``t`` from 0 to ``x``, with the parameter
    ``m = 1 - m1``.

    ``F`` always rises, by the same amount over each period ``pi`` of its integrand. For ``m1`` close to 0, ``F`` is a
    staircase: it has a steep step at each odd multiple of ``pi/2``, where its slope is ``1/sqrt(m1)``, and is flattest
    halfway between 2 steps, where its slope is 1.

    - ``m1`` is the complementary parameter, from 1e-300 to below 1. The formula takes ``m1``, not ``m``, because ``m``
      as a float64 cannot come closer to 1 than about 1e-16.
    - ``n`` picks the root's reference point: ``n = 0`` picks 0, which lies halfway between 2 steps, and ``n = 1`` picks
      ``pi/2``, which lies on a steep step. These 2 points are enough, because ``F(r + offset) - F(r)`` stays the same
      when ``r`` moves by ``pi``.
    - ``d`` is the root's offset from that point, at ``c = 0``: ``r = n*pi/2 + d``.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    Every interval holds 1 root, because ``F`` always rises.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``F(r + offset) - F(r)`` with `incomplete_elliptic_integral_first_kind_difference`, where
    ``offset = x - c - r``. The addition theorem of ``F`` gives that difference as 1 value of ``F``, so that nothing
    cancels next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §19.2(ii), equation 19.2.4 for the definition, where the
          modulus ``k`` is ``sqrt(m)``. https://dlmf.nist.gov/19.2
    """

    number = (2, 7, 9, 1)
    name = "Incomplete elliptic integral of the 1st kind"
    stable_id = "mpotkq7h"
    param_names = ("m1", "n", "d", "d1", "d2")
    param_conditions = (IncompleteEllipticIntegralOfTheFirstKindParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, m1: float, n: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + offset) - F(r)`` at ``r = n*pi/2 + d`` and ``offset = x - c - r``."""
        r = 0.5 * math.pi * n + d
        return incomplete_elliptic_integral_first_kind_difference(offset_from_root(x, c, r), r, m1)

    def interval_bounds(self, m1: float, n: float, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``, with ``r = n*pi/2 + d``."""
        r = 0.5 * math.pi * n + d
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: on a steep step, halfway between 2 steps, next to a steep step, and across many steps.

        - On a step: ``n = 1`` and ``d = 0``, with ``m1`` from 1 down to 10^-300. The step gets steeper, and the test
          problems harder, as ``m1`` falls.

          The float next to ``pi/2`` lies about 6e-17 left of the middle of the step, so for ``m1`` below about 1e-33,
          most of the step's rise lies right of the root.
        - Halfway between 2 steps: ``n = 0`` and ``d = 0``, with the same values of ``m1``.
        - Next to a step: ``n = 1``, with ``d`` from 2^-30 to 1 and ``m1`` from 10^-2 down to 10^-300.
        - Across many steps: ``n = 1`` and ``d = 0``, with the same values of ``m1`` as next to a step, and with ``d2``
          from 16 to 2^30. The test problems get easier as ``d2`` grows, because the staircase then resembles a line.

        Both bounds lie at a distance of 1/8 to 8 from the root, so that the interval ranges from part of a period to
        5 periods. The recipe across many steps is the exception: its upper bound lies further away.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m1", -300.0, 0.0, 5.0, ParamNotation.POW10),
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -3.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -3.0, 3.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The root lies on a step. The closer m is to 1, the steeper the step, and the harder the test "
                    "problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m1", -300.0, 0.0, 10.0, ParamNotation.POW10),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -3.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -3.0, 3.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=60,
                summary=(
                    "The root lies halfway between 2 steps, where the function is flattest. Test problems get harder "
                    "the wider the interval is."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m1", -300.0, 0.0, 5.0, ParamNotation.POW10),
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("d", -30.0, 0.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", -3.0, 3.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -3.0, 3.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=250,
                summary=(
                    "The root lies right of a step, from next to it to the flat stretch beyond. The closer to the "
                    "step, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m1", -300.0, 0.0, 5.0, ParamNotation.POW10),
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -3.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 4.0, 30.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=70,
                summary=(
                    "The interval holds from a few to extremely many steps, and the root lies on one of the first. "
                    "With even more steps, the function is too close to a straight line for a valid test problem."
                ),
            ),
        )

    def check_param_tuple_validity(self, m1: float, n: float, d: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = IncompleteEllipticIntegralOfTheFirstKindParamConditions
        if not _LOWEST_M1 <= m1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.M1_IS_IN_RANGE)
        elif n not in (0.0, 1.0):
            return ParamTupleValidity.new_invalid(conditions.N_IS_0_OR_1)
        elif not (d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(
            params={"m1": 0.25, "n": 0.0, "d": 0.0, "d1": 1.0, "d2": 4.0}, x=0.0, c=0.0, expected=0.0
        ),
        FormulaTestCase.value(
            params={"m1": 0.25, "n": 0.0, "d": 0.5, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.5, expected=0.0
        ),
        # F(1)
        FormulaTestCase.value(
            params={"m1": 0.25, "n": 0.0, "d": 0.0, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=1.1424687973492962
        ),
        # F(3.5) - F(0.5), across a steep step
        FormulaTestCase.value(
            params={"m1": 0.25, "n": 0.0, "d": 0.5, "d1": 1.0, "d2": 4.0}, x=3.5, c=0.0, expected=4.1611262112976375
        ),
        # F(pi/2 - 0.875) - F(pi/2 + 0.125)
        FormulaTestCase.value(
            params={"m1": 0.0625, "n": 1.0, "d": 0.125, "d1": 1.0, "d2": 4.0},
            x=0.5 * math.pi - 0.875,
            c=0.0,
            expected=-2.5287037721133316,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"m1": 0.0, "n": 1.0, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 1e-301, "n": 1.0, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 1.0, "n": 1.0, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.25, "n": 0.5, "d": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m1": 0.25, "n": 1.0, "d": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"m1": 0.25, "n": 1.0, "d": 0.0, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.interval_bounds(
            params={"m1": 0.25, "n": 1.0, "d": 0.5, "d1": 1.0, "d2": 4.0},
            expected=(0.5 * math.pi - 0.5, 0.5 * math.pi + 4.5),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class IncompleteEllipticIntegralOfTheFirstKindPresentation(
    FormulaPresentation, formula=IncompleteEllipticIntegralOfTheFirstKind
):
    """This class declares what a reader sees of `IncompleteEllipticIntegralOfTheFirstKind`."""

    param_presentations = (
        ParamPresentation(
            "m1",
            latex_symbol="m_1",
            meaning="The complementary parameter $1 - m$, where $m$ is the usual parameter of the integral. "
            "The closer $1 - m$ is to 0, the steeper the steps.",
        ),
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The root's reference point: $\x = 0$ for $\param{n} = 0$, and "
            r"$\x = \frac{\pi}{2}$ for $\param{n} = 1$.",
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The root's offset from the reference point that $\param{n}$ picks, at $\c = 0$.",
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = (
        (r"\fn{F}(\x)", r"\int_0^{\x} \frac{1}{\sqrt{\cos^2(t) + \param{m1} \sin^2(t)}} \, dt"),
        (r"\tmp{r}", r"\frac{\param{n} \pi}{2} + \param{d}"),
    )
    expression = r"\fn{F}(\x - \c) - \fn{F}(\tmp{r})"
    interval = (
        r"\left[\frac{\param{n} \pi}{2} + \param{d} - \param{d1}, "
        r"\frac{\param{n} \pi}{2} + \param{d} + \param{d2}\right]"
    )
    summary = (
        "The incomplete elliptic integral of the 1st kind minus a level, with 1 root: on a steep step of the "
        "staircase that this function forms, next to a step, or halfway between 2 steps."
    )
    notes = (
        r"$\fn{F}$ is the incomplete elliptic integral of the 1st kind with the parameter $m = 1 - \param{m1}$, whose "
        r"integrand is usually written as $\frac{1}{\sqrt{1 - m \sin^2(t)}}$. $\fn{F}$ has a step at each odd multiple "
        r"of $\frac{\pi}{2}$, where its slope is $\frac{1}{\sqrt{\param{m1}}}$.",
        r"A float can't hold $\frac{\pi}{2}$ exactly, so for $\param{n} = 1$ and $\param{d} = 0$, the root lies about "
        r"$6 \cdot 10^{-17}$ left of the middle of the step. For $\param{m1}$ below about $10^{-33}$, the step is "
        "narrower than that distance, so most of its rise lies right of the root.",
        root_moves_by_c_note(r"\tmp{r}"),
        offset_from_root_note(r"\tmp{r}"),
        r"The addition theorem of $\fn{F}$ gives the difference of the 2 values of $\fn{F}$ as 1 value of $\fn{F}$. "
        r"The formula computes that value, so that $f$ keeps full precision next to the root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
