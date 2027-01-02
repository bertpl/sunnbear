"""This formula is the double exponential ``exp(exp(x - (d1 + d2)*c))`` minus its value at the root."""

import math

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamCoupledGrid,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import offset_from_root

# ``exp(r)`` underflows to 0 below about r = -745, where the computed f would be 0 on both sides of the root;
# `_LOWEST_ROOT` keeps the root above -745.
_LOWEST_ROOT = -700.0


class DoubleExponentialParamConditions(ParamConditionsEnum):
    """`DoubleExponentialParamConditions` holds the conditions on the parameters of `DoubleExponential`."""

    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$"
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$\param{r} \ge -700$, so that $f$ stays nonzero on both sides of the root"
    )


class DoubleExponential(Formula):
    """`DoubleExponential` is ``E(x - (d1 + d2)*c) - E(r)`` on ``[r - d1, r + d2]``, with ``E(z) = exp(exp(z))``.

    - Left of about ``z = -5``, ``E`` is nearly constant at 1, so an interval reaching there gives f a flat left tail.
    - Right of about ``z = -5``, ``E`` grows doubly exponentially, until it overflows above ``z = 6.56``.

    ``r`` is the root at ``c = 0``, and ``d1`` and ``d2`` are its distances to the lower and the upper bound.

    ``c`` shifts x by ``d1 + d2``, the interval's width, per unit of ``c``, so the root lies at
    ``x = r + (d1 + d2)*c``.

    The formula computes f as ``exp(exp(r))*expm1(exp(r)*expm1(offset))``, with ``offset`` the offset of x from the
    root. The difference ``E(r + offset) - E(r)`` as written would lose its leading digits next to the root, and would
    be exactly 0 where ``r + offset`` and ``r`` both lie below about ``z = -37``, because ``E(z)`` rounds to 1 there.
    """

    number = (3, 2, 1, 1)
    name = "Double exponential"
    stable_id = "g7x7i4tc"
    param_names = ("r", "d1", "d2")
    param_conditions = (DoubleExponentialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``E(r + offset) - E(r)`` through 2 nested ``expm1``, at ``offset = x - (d1 + d2)*c - r``."""
        offset = offset_from_root(x, (d1 + d2) * c, r)
        exp_r = math.exp(r)
        return math.exp(exp_r) * math.expm1(exp_r * math.expm1(offset))

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 7 recipes: 3 for the interval's width, 1 for the growth, and 3 for a flat left tail.

        - The 3 recipes that widen the interval put the root in its middle or close to one of its bounds:
          - Their smallest distance from the root to a bound is 10^-11, because at a smaller one candidate validation
            rejects the function as linear.
          - They need ``r = 0``, because away from 0 validation rejects a narrow interval: its bound-to-width ratio
            exceeds `MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO`.
        - The growth recipe moves the root from the start of the growth toward the overflow, so that f spans many
          orders of magnitude within the interval. Its largest ``r`` and ``d2`` keep the upper bound below 6.56,
          where ``E`` overflows. Candidate validation rejects the tuples in which ``abs(f)`` exceeds
          `HIGHEST_ABS_FUNCTION_VALUE` at the upper bound.
        - The recipe of the long flat left tail sweeps ``d1``, because a longer tail makes the test problem harder. The
          sweep stops at 10^6, because validation rejects the c-range as too narrow for a much longer tail.
        - The 2 recipes with the upper bound at 0 move the root itself from near the start of the growth far out into
          the flat tail, so that f is far smaller around the root than at the upper bound.
        """
        remark = "The function ranges from almost a straight line to clearly curved."
        return (
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -11.0, 0.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", -11.0, 0.0, 0.1, ParamNotation.POW10),
                ),
                summary=f"The root lies in the middle of the interval. {remark}",
            ),
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -10.0, 0.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", -11.0, -1.0, 0.1, ParamNotation.POW10),
                ),
                summary=f"The root lies near the upper bound. {remark}",
            ),
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -11.0, -1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", -10.0, 0.0, 0.1, ParamNotation.POW10),
                ),
                summary=f"The root lies near the lower bound. {remark}",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -4.0, 5.0, 1.0),
                    ParamAxis("d1", -1.0, 1.0, 0.25, ParamNotation.POW10),
                    ParamAxis("d2", -1.0, 0.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=100,
                summary=(
                    "The root lies in the growth, from its gentle start to where it is extremely steep. Test problems "
                    "are hardest in the steepest growth."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -5.0, 5.0, 1.0),
                    ParamAxis("d1", 1.0, 6.0, 0.25, ParamNotation.POW10),
                    ParamAxis("d2", -2.0, 0.0, 0.25, ParamNotation.POW10),
                ),
                n_tuples=160,
                summary=(
                    "A long to extremely long flat tail left of the root. Test problems get harder as the tail gets "
                    "longer, and as the root moves further into the growth."
                ),
            ),
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.5, 2.8, 0.1, ParamNotation.NEG_POW10),
                    ParamAxis("d1", 1.0, 1.0, 1.0),
                    ParamAxis("d2", 0.5, 2.8, 0.1, ParamNotation.POW10),
                ),
                summary=(
                    "The root lies anywhere from near the start of the growth to far out in the flat left tail, with "
                    "only a short piece of the interval left of the root. Test problems get harder further out in the "
                    "tail."
                ),
            ),
            ParamCoupledGrid(
                axes=(
                    ParamAxis("r", 0.5, 2.8, 0.1, ParamNotation.NEG_POW10),
                    ParamAxis("d1", 1000.0, 1000.0, 1.0),
                    ParamAxis("d2", 0.5, 2.8, 0.1, ParamNotation.POW10),
                ),
                summary=(
                    "The root lies anywhere from near the start of the growth to far out in the flat left tail, with a "
                    "long piece of tail left of the root. That makes the test problems much harder than with only a "
                    "short piece."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DoubleExponentialParamConditions
        if not (d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)
        elif not r >= _LOWEST_ROOT:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        else:
            return ParamTupleValidity.new_valid()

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
    definitions = ((r"\fn{E}(\x)", r"\exp(\exp(\x))"),)
    expression = r"\fn{E}(\x - (\param{d1} + \param{d2}) \, \c) - \fn{E}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The exponential of an exponential minus its value at the root: nearly a straight line on a narrow interval, "
        "and on a wide one a flat left tail followed by growth over many orders of magnitude."
    )
    notes = (
        root_moves_by_c_note(r"\param{r}", shift_latex=r"(\param{d1} + \param{d2}) \, \c"),
        r"$\c$ moves the root in units of the interval's width $\param{d1} + \param{d2}$.",
        offset_from_root_note(
            r"\param{r}",
            shift_latex=r"(\param{d1} + \param{d2}) \, \c",
            shift_text=r"the rounded product $(\param{d1} + \param{d2}) \, \c$",
        ),
        r"The formula computes the difference as $$\exp(\exp(\param{r})) \left(\exp\left(\exp(\param{r}) (\exp(\Delta) "
        r"- 1)\right) - 1\right),$$ with each $\exp(\cdot) - 1$ computed by a single function, not by a subtraction, "
        r"so that $f$ keeps full precision next to its root, also in the flat left tail, where both values of $\fn{E}$ "
        r"round to 1.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda d1, d2: d1 + d2)
