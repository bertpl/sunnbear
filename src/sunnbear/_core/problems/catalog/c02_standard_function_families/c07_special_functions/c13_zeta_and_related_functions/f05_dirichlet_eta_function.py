"""This formula is the Dirichlet eta function minus its value at a root, ``eta(x - c) - eta(r)``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note, offset_from_root_note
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
    HIGHEST_ABS_FUNCTION_VALUE,
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    dirichlet_eta_difference,
    gamma_function,
    offset_from_root,
)

# At this offset from the root of any valid tuple, ``eta`` equals its limit 1 in float64.
_OFFSET_AT_LIMIT = 1e6
# `dirichlet_eta_difference` keeps its accuracy next to a root r above `_LOWEST_R_BETWEEN_EVEN_INTEGERS`, and next to
# every negative even integer.
_LOWEST_R_BETWEEN_EVEN_INTEGERS = -4.0


class DirichletEtaFunctionParamConditions(ParamConditionsEnum):
    """`DirichletEtaFunctionParamConditions` holds the conditions on the parameters of `DirichletEtaFunction`."""

    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$"
    SUM_IS_ACCURATE_NEXT_TO_ROOT = (
        r"$\param{r} > -4$, or $\param{r}$ is a negative even integer, because next to any other root, the terms of "
        "the alternating sum would nearly cancel"
    )
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$1 - \eta(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )
    FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"$|f| \le 10^{150}$ for every $\c$ of the benchmark, so that $f$ stays far from overflow"
    )
    LOWER_BOUND_IS_NO_ZERO_OF_ETA = (
        r"$\param{r} - \param{d1}$ is not a negative even integer, so that the lower bound is not a zero of $\eta$"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"


class DirichletEtaFunction(Formula):
    """`DirichletEtaFunction` is ``eta(x - c) - eta(r)`` on the interval ``[r - d1, r + d2]``.

    ``eta(x) = 1 - 2^-x + 3^-x - 4^-x + ... = (1 - 2^(1 - x))*zeta(x)``, continued to the whole real line:

    - from its root at -2 on, it rises through 1/2 at 0 and ``ln(2)`` at 1 toward its limit 1, which it approaches as
      ``1 - 2^-x``;
    - left of -2, it has a root at every even integer, and between each 2 of them a wave whose height grows faster than
      any exponential toward minus infinity. Its first wave, between -4 and -2, is only about 1/8 deep.

    The parameters are:

    - ``r`` is a root at ``c = 0``: a negative even integer, where ``eta(r)`` is 0, or any other x above -4, where the
      root is a crossing of the level ``eta(r)``.
    - ``d1`` and ``d2`` are the distances from that root to the lower and the upper bound.

    A tuple is valid only when the function has opposite signs at both bounds. The interval holds more than 1 root if
    it reaches over waves that cross the level.

    ``c`` shifts x, so every root moves by ``c``.

    The formula computes ``eta(r + offset) - eta(r)`` with `dirichlet_eta_difference`, where ``offset = x - c - r``.
    This difference does not cancel next to the root at ``r + c``, also where ``eta`` is nearly flat close to its limit
    1.

    References:
        - NIST Digital Library of Mathematical Functions, §25.2, whose formula 25.2.3 gives ``zeta(x)`` as
          ``eta(x)/(1 - 2^(1 - x))``. https://dlmf.nist.gov/25.2
    """

    number = (2, 7, 13, 5)
    name = "Dirichlet eta function"
    stable_id = "uxfilfzo"
    param_names = ("r", "d1", "d2")
    param_conditions = (DirichletEtaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``eta(r + offset) - eta(r)`` with `dirichlet_eta_difference`, at ``offset = x - c - r``."""
        return dirichlet_eta_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 1 at the roots of ``eta``, 2 with a level near the limit 1, and 1 with a lower level.

        - The roots of ``eta``: ``r = -2``, with ``d1`` from 0.5 to 120 and ``d2`` from 1 to 2^40.
        - Near the limit 1, without waves: ``r`` from 1 to 512, with ``d1`` from 0.1 to 2 and ``d2`` from 4 to 2^40. The
          lower bound is at least -1.
        - Near the limit 1, often with waves: ``r`` from 1 to 512, with ``d1`` from 4 to 150 and ``d2`` from 32 to 2^40.
        - A lower level, from the lowest value of ``eta`` between -4 and -2 up to ``ln(2)``: ``r`` from -4 to 1, with
          ``d1`` from 1/4 to 2^7 and ``d2`` from 1/4 to 2^30.

        In the invalid tuples, the function has the same sign at both bounds, ``|f|`` can exceed
        `HIGHEST_ABS_FUNCTION_VALUE` for a ``c`` of the c-range, or the lower bound is a root of ``eta``.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -2.0, -2.0, 1.0),
                    ParamAxis("d1", 0.5, 120.0, 0.5),
                    ParamAxis("d2", 0.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=270,
                summary=(
                    "The level is 0, so the roots lie at the negative even integers, on waves that grow extremely fast "
                    "to the left. More waves and wider intervals are harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", 0.0, 9.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", 0.1, 2.0, 0.1),
                    ParamAxis("d2", 2.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=90,
                summary=(
                    "The root lies on the rise toward the limit 1, up to where the function is nearly flat, and the "
                    "interval holds no waves. Wider intervals are harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", 0.0, 9.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d1", 4.0, 150.0, 1.0),
                    ParamAxis("d2", 5.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=220,
                summary=(
                    "The rightmost root lies on the rise toward the limit 1, and many intervals also hold waves that "
                    "grow extremely fast to the left."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -4.0, 1.0, 0.05),
                    ParamAxis("d1", -2.0, 7.0, 0.25, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The level lies lower, from close to the bottom of the shallow valley between $-4$ and $-2$ up to "
                    "about 0.7. Many intervals also hold waves left of this valley, and more waves are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DirichletEtaFunctionParamConditions
        if not (d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)
        elif not (r > _LOWEST_R_BETWEEN_EVEN_INTEGERS or r % 2.0 == 0.0):
            return ParamTupleValidity.new_invalid(conditions.SUM_IS_ACCURATE_NEXT_TO_ROOT)
        # the difference between the limit 1 and eta(r)
        elif not dirichlet_eta_difference(_OFFSET_AT_LIMIT, r) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)

        # A wave inside the interval can be higher than ``|f|`` at both bounds, and the search for the c-range checks
        # ``|f|`` only at the bounds.
        lower, _ = self.interval_bounds(r, d1, d2)
        if not self._highest_possible_abs_value(lower) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        elif lower < 0.0 and lower % 2.0 == 0.0:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_IS_NO_ZERO_OF_ETA)
        elif not self._has_opposite_signs_at_bounds(r, d1, d2):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"r": -2.0, "d1": 1.0, "d2": 4.0}, x=-2.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": -2.0, "d1": 1.0, "d2": 4.0}, x=-1.75, c=0.25, expected=0.0),
        # eta(-3) = -1/8, eta(0) = 1/2 and eta(1) = ln(2)
        FormulaTestCase.value(params={"r": -2.0, "d1": 1.0, "d2": 4.0}, x=-3.0, c=0.0, expected=-1.0 / 8.0),
        FormulaTestCase.value(params={"r": -2.0, "d1": 1.0, "d2": 4.0}, x=0.5, c=0.5, expected=0.5),
        FormulaTestCase.value(params={"r": -2.0, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=math.log(2.0)),
        # eta(4) - eta(2) = 7*pi^4/720 - pi^2/12
        FormulaTestCase.value(
            params={"r": 2.0, "d1": 1.0, "d2": 8.0},
            x=4.0,
            c=0.0,
            expected=7.0 * math.pi**4 / 720.0 - math.pi**2 / 12.0,
        ),
        # far right of the root, f is 1 - eta(40) = 2^-40 - 3^-40 + 4^-40 - ...
        FormulaTestCase.value(
            params={"r": 40.0, "d1": 1.0, "d2": 1e6},
            x=1e6,
            c=0.0,
            expected=2.0**-40 - 3.0**-40 + 4.0**-40,
            rtol=1e-14,
            atol=0.0,
        ),
        FormulaTestCase.invalid(params={"r": -2.0, "d1": 0.0, "d2": 4.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"r": -2.0, "d1": 1.0, "d2": 0.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"r": -4.5, "d1": 1.0, "d2": 1.0}),  # below -4, and not an even integer
        FormulaTestCase.invalid(params={"r": 1001.0, "d1": 1.0, "d2": 4.0}),  # f gets too small right of the root
        FormulaTestCase.invalid(params={"r": -2.0, "d1": 125.0, "d2": 4.0}),  # f gets too large on the left
        FormulaTestCase.invalid(params={"r": 1.0, "d1": 5.0, "d2": 4.0}),  # the root of eta at -4 on the lower bound
        FormulaTestCase.invalid(params={"r": -2.0, "d1": 3.0, "d2": 4.0}),  # 2 roots, and f is positive at both bounds
        FormulaTestCase.interval_bounds(params={"r": -4.0, "d1": 0.5, "d2": 8.0}, expected=(-4.5, 4.0)),
    )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _highest_possible_abs_value(lower: float) -> float:
        """Return an upper bound of ``|eta(x - c)|`` on the waves, for an interval with the lower bound `lower`.

        The result is an upper bound only where ``|eta|`` nears `HIGHEST_ABS_FUNCTION_VALUE`. That far left, the level
        ``eta(r)``, which is at most about 1 in size, is too small to matter.
        """
        # The c-range ends at the latest where a root of f reaches the lower bound. That far left, the roots of f lie
        # right next to the even integers, so ``x - c`` stays right of the even integer at or left of `lower`.
        even_integer_at_or_below_lower = 2.0 * math.floor(0.5 * min(lower, 0.0))
        # ``|eta(x)|`` is ``(2^(1 - x) - 1)*|zeta(x)|``, and the reflection formula gives ``|zeta(x)|`` as
        # ``2*(2*pi)^(x - 1)*|sin(pi*x/2)|*Gamma(1 - x)*zeta(1 - x)``. The product of the 2 powers is below
        # ``pi^(x - 1)``. Where ``|eta|`` nears the limit, ``pi^(x - 1)*Gamma(1 - x)`` grows as x decreases, and
        # ``2*zeta(1 - x)`` is below 2.1.
        return (
            2.1
            * math.pi ** (even_integer_at_or_below_lower - 1.0)
            * gamma_function(1.0 - even_integer_at_or_below_lower)
        )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DirichletEtaFunctionPresentation(FormulaPresentation, formula=DirichletEtaFunction):
    """This class declares what a reader sees of `DirichletEtaFunction`."""

    param_presentations = (
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of a root at $\c = 0$. If $\param{r}$ is a negative even integer, the level "
                r"$\eta(\param{r})$ is 0."
            ),
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from that root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from that root to the upper bound."),
    )
    expression = r"\eta(\x - \c) - \eta(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The Dirichlet eta function minus a level. On the right, the eta function rises toward its limit 1, where it "
        "gets nearly flat. On the left, it swings around 0 in waves that grow faster than any exponential. The "
        "interval holds from 1 to many roots."
    )
    notes = (
        r"$\eta(\x) = 1 - \frac{1}{2^{\x}} + \frac{1}{3^{\x}} - \frac{1}{4^{\x}} + \dots$ for $\x > 0$, and "
        r"$\eta(\x) = \left(1 - 2^{1 - \x}\right) \zeta(\x)$ on the whole real line, where $\zeta$ is the Riemann zeta "
        r"function. At $\x = 1$, the pole of $\zeta$, $\eta$ is $\ln(2)$.",
        every_root_moves_by_c_note(),
        offset_from_root_note(r"\param{r}", root_name=r"the root at $\param{r} + \c$"),
        r"Next to the root at $\param{r} + \c$, the formula subtracts the 2 values of $\eta$ term by term in an "
        r"alternating sum, each term in a form proportional to $\Delta$, so that the difference does not cancel, also "
        r"where both values lie close to the limit 1. If $\param{r}$ is a negative even integer, the subtraction drops "
        r"out, because $\eta(\param{r}) = 0$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
