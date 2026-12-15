"""This formula is the double exponential ``exp(exp(x - (d1 + d2)*c))`` minus its value at the root."""

import math

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamCoupledGrid,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import offset_from_root

# ``E(z) = exp(exp(z))`` overflows float64 above about z = 6.56; `_HIGHEST_UPPER_BOUND` keeps the interval below that.
_HIGHEST_UPPER_BOUND = 6.5
# ``exp(r)`` underflows below about r = -745, where the computed f would be 0 everywhere left of the root;
# `_LOWEST_ROOT` keeps the root above that.
_LOWEST_ROOT = -700.0


class DoubleExponential(Formula):
    """`DoubleExponential` is ``E(x - (d1 + d2)*c) - E(r)`` on ``[r - d1, r + d2]``, with ``E(z) = exp(exp(z))``.

    - Left of about ``z = -5``, ``E`` is nearly constant at 1, so an interval reaching there gives f a flat left tail.
    - Right of about ``z = -5``, ``E`` grows doubly exponentially, until it overflows above ``z = 6.56``.

    ``r`` is the root at ``c = 0``, and ``d1`` and ``d2`` are its distances to the lower and the upper bound.

    ``c`` shifts x by ``d1 + d2``, the interval's width, per unit of ``c``, so the root lies at
    ``x = r + (d1 + d2)*c``.

    The formula computes f as ``exp(exp(r))*expm1(exp(r)*expm1(u))``, with ``u`` the offset of x from the root. The
    difference ``E(r + u) - E(r)`` as written would lose its leading digits next to the root, and would be exactly 0
    where ``r + u`` and ``r`` both lie below about ``z = -37``, because ``E(z)`` rounds to 1 there.
    """

    number = (3, 2, 1, 1)
    name = "Double exponential"
    param_names = ("r", "d1", "d2")

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``E(r + u) - E(r)`` through 2 nested ``expm1``, at ``u = x - (d1 + d2)*c - r``."""
        u = offset_from_root(x, (d1 + d2) * c, r)
        exp_r = math.exp(r)
        return math.exp(exp_r) * math.expm1(exp_r * math.expm1(u))

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 7 recipes: 3 that widen the interval around a root at 0, 1 on the growth, and 3 with a flat left tail.

        - The 3 recipes that widen the interval put the root in its middle or close to one of its bounds:
          - Their smallest distance from the root to a bound is 10^-11, because at a smaller one candidate validation
            rejects the function as linear.
          - They need ``r = 0``, because away from 0 validation rejects a narrow interval: its bound-to-width ratio
            exceeds `MAX_BOUND_TO_WIDTH_RATIO`.
        - The growth recipe moves the root from the start of the growth toward the overflow, so that f spans many
          orders of magnitude within the interval.
        - The recipe of the long flat left tail sweeps ``d1``, because a longer tail makes the test problem harder. It
          stops at 10^6, because validation rejects the c-range as too narrow for a much longer tail.
        - The 2 recipes with the root itself in the flat tail put the upper bound at 0, so that f is tiny around the
          root and far larger at the upper bound. One has a short tail left of the root, the other a long one.
        """
        return (
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -11.0, 0.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", -11.0, 0.0, 0.1, ParamNotation.POW10),
                ),
                summary=(
                    r"Narrow to moderate interval, root in the middle: $\param{r} = 0$, and $\param{d1} = \param{d2}$ "
                    r"from $10^{-11}$, the smallest distance at which the function is not too close to a straight "
                    r"line, to 1."
                ),
            ),
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -10.0, 0.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", -11.0, -1.0, 0.1, ParamNotation.POW10),
                ),
                summary=(
                    r"Narrow to moderate interval, root near the upper bound: $\param{r} = 0$, $\param{d2}$ from "
                    r"$10^{-11}$ to $10^{-1}$, and $\param{d1} = 10 \, \param{d2}$."
                ),
            ),
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -11.0, -1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", -10.0, 0.0, 0.1, ParamNotation.POW10),
                ),
                summary=(
                    r"Narrow to moderate interval, root near the lower bound: $\param{r} = 0$, $\param{d1}$ from "
                    r"$10^{-11}$ to $10^{-1}$, and $\param{d2} = 10 \, \param{d1}$."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -4.0, 5.0, 1.0),
                    ParamAxis("d1", -1.0, 1.0, 0.25, ParamNotation.POW10),
                    ParamAxis("d2", -1.0, 0.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=100,
                summary=(
                    r"Growth: $\param{r}$ from $-4$, the start of the growth, to 5, $\param{d1}$ from $10^{-1}$ to "
                    r"10, and $\param{d2}$ from $10^{-1}$ to 1, which keeps the upper bound below 6.56, where $f$ "
                    r"overflows."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -5.0, 5.0, 1.0),
                    ParamAxis("d1", 1.0, 6.0, 0.25, ParamNotation.POW10),
                    ParamAxis("d2", -2.0, 0.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=160,
                summary=(
                    r"Long flat left tail: $\param{r}$ from $-5$ to 5, $\param{d1}$ from 10 to $10^6$, the longest "
                    r"tail at which validation still accepts the range of $\c$ as wide enough, and "
                    r"$\param{d2}$ from $10^{-2}$ to 1."
                ),
            ),
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.5, 2.8, 0.1, ParamNotation.NEG_POW10),
                    ParamAxis("d1", 1.0, 1.0, 1.0),
                    ParamAxis("d2", 0.5, 2.8, 0.1, ParamNotation.POW10),
                ),
                summary=(
                    r"Root in the flat tail, short tail left of it: $\param{d2}$ from $10^{0.5}$ to $10^{2.8}$ and "
                    r"$\param{r} = -\param{d2}$, which puts the upper bound at 0, with $\param{d1} = 1$."
                ),
            ),
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.5, 2.8, 0.1, ParamNotation.NEG_POW10),
                    ParamAxis("d1", 1000.0, 1000.0, 1.0),
                    ParamAxis("d2", 0.5, 2.8, 0.1, ParamNotation.POW10),
                ),
                summary=(
                    r"Root in the flat tail, long tail left of it: $\param{d2}$ from $10^{0.5}$ to $10^{2.8}$ and "
                    r"$\param{r} = -\param{d2}$, which puts the upper bound at 0, with $\param{d1} = 1000$."
                ),
            ),
        )

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return d1 > 0.0 and d2 > 0.0 and r >= _LOWEST_ROOT and r + d2 <= _HIGHEST_UPPER_BOUND

    test_cases = (
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=0.0),  # the root
        # c = 1/4 moves the root by a quarter of the interval's width 2
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 1.0}, x=0.5, c=0.25, expected=0.0),
        # at the upper bound, f is exp(e) - e
        FormulaTestCase.value(
            params={"r": 0.0, "d1": 1.0, "d2": 1.0}, x=1.0, c=0.0, expected=math.exp(math.e) - math.e, rtol=1e-14
        ),
        # deep in the flat left tail, E is 1
        FormulaTestCase.value(
            params={"r": 0.0, "d1": 1000.0, "d2": 1.0}, x=-1000.0, c=0.0, expected=1.0 - math.e, rtol=1e-14
        ),
        # with the root in the flat tail too, at -100, f is about exp(-1000) - exp(-100), where E(x) - E(r) as written
        # would round to 0
        FormulaTestCase.value(
            params={"r": -100.0, "d1": 900.0, "d2": 1.0}, x=-1000.0, c=0.0, expected=-math.exp(-100.0), atol=0.0
        ),
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 1.0, "d2": 0.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"r": 6.0, "d1": 1.0, "d2": 1.0}),  # f overflows at the upper bound
        FormulaTestCase.invalid(params={"r": -800.0, "d1": 1.0, "d2": 1.0}),  # exp(r) underflows to 0
        FormulaTestCase.interval_bounds(params={"r": 2.0, "d1": 10.0, "d2": 0.5}, expected=(-8.0, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DoubleExponentialPresentation(FormulaPresentation, formula=DoubleExponential):
    """This class declares what a reader sees of `DoubleExponential`."""

    param_presentations = (
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = (
        (r"\fn{E}(\x)", r"\exp(\exp(\x))"),
        (r"\tmp{u}", r"\x - (\param{d1} + \param{d2}) \, \c - \param{r}"),
    )
    expression = r"\fn{E}(\param{r} + \tmp{u}) - \fn{E}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The exponential of an exponential minus its value at the root: nearly a straight line on a narrow interval, "
        "and on a wide one a flat left tail followed by growth over many orders of magnitude."
    )
    notes = (
        r"$\c$ moves the root in units of the interval's width $\param{d1} + \param{d2}$.",
        offset_from_root_note(r"\param{r}", shift_text=r"the rounded product $(\param{d1} + \param{d2}) \, \c$"),
        r"The formula computes the difference as $$\exp(\exp(\param{r})) \left(\exp\left(\exp(\param{r}) "
        r"(\exp(\tmp{u}) - 1)\right) - 1\right),$$ with each $\exp(\cdot) - 1$ computed by a single function, not by a "
        r"subtraction, so that $f$ keeps full precision next to its root, also in the flat left tail, where both "
        r"values of $\fn{E}$ round to 1.",
    )
    param_conditions = (
        r"$\param{d1} > 0$ and $\param{d2} > 0$",
        r"$\param{r} \ge -700$, so that $f$ stays nonzero left of the root",
        r"$\param{r} + \param{d2} \le 6.5$, so that $f$ stays finite on the interval",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda d1, d2: d1 + d2)
