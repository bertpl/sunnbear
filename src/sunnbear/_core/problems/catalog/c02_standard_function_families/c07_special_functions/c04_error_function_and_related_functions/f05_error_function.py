"""This formula is the error function minus its value at the root, ``erf(x - c) - erf(r)``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS, erf_difference, offset_from_root


class ErrorFunctionParamConditions(ParamConditionsEnum):
    """`ErrorFunctionParamConditions` holds the conditions on the parameters of `ErrorFunction`."""

    R_IS_NOT_NEGATIVE = (
        r"$\param{r} \ge 0$, because a negative $\param{r}$ would give the mirror images of the same test problems: "
        r"$\operatorname{erf}$ is odd"
    )
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$1 - \operatorname{erf}(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )
    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$"


class ErrorFunction(Formula):
    """`ErrorFunction` is ``erf(x - c) - erf(r)`` on the interval ``[r - d1, r + d2]``.

    ``erf(x)`` is ``2/sqrt(pi)`` times the integral of ``exp(-t^2)`` over ``t`` from 0 to ``x``. It is odd, and always
    rises, from -1 to 1. For a large ``x``, ``1 - erf(x)`` falls about as ``exp(-x^2)/(sqrt(pi)*x)``, so ``erf`` is
    extremely flat there.

    - ``r`` is the root at ``c = 0``, at least 0. At ``r = 0``, the level ``erf(r)`` is 0, and the root is the zero of
      ``erf``. A negative ``r`` would give the mirror images of the same test problems.

      Right of the root, f is at most ``1 - erf(r)``. A tuple is valid only when that value is at least
      `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`, so that f does not underflow to 0 there.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``erf(r + offset) - erf(r)`` with `erf_difference`, where ``offset = x - c - r``, so that the
    difference does not cancel next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §7.2. https://dlmf.nist.gov/7.2
    """

    number = (2, 7, 4, 5)
    name = "Error function"
    stable_id = "w9zm5xqq"
    param_names = ("r", "d1", "d2")
    param_conditions = (ErrorFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``erf(r + offset) - erf(r)`` at ``offset = x - c - r``."""
        return erf_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a root at the zero of erf, a root on its rise, and a root on its tail.

        - The zero: ``r = 0``, ``d1`` from 1/4 to 2^20, and ``d2`` from 1/4 to 2^40.
        - On the rise: ``r`` from 1/4 to 2, ``d1`` from 1/4 to 2^40, and ``d2`` from 2^20 to 2^40.
        - On the tail: ``r`` from 2.5 to 16, ``d1`` from 1 to 2^40, and ``d2`` from 2^6 to 2^40. ``r`` stops at 16,
          because a larger ``r`` hardly changes the difficulty.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -2.0, 20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The root is the zero of erf itself, at 0. The interval ranges from narrow to extremely wide, and "
                    "usually reaches much further on 1 side than on the other."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.25, 2.0, 0.25),
                    ParamAxis("d1", -2.0, 40.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 20.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=95,
                summary=(
                    "The root lies on the rise, right of 0, and the interval is so wide that the function looks like a "
                    "step."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 2.5, 16.0, 0.5),
                    ParamAxis("d1", 0.0, 40.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 6.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The root lies far out on the tail, where the function has nearly leveled off, and the interval "
                    "can be extremely wide. A root even further out hardly changes the difficulty."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ErrorFunctionParamConditions
        if not r >= 0.0:
            return ParamTupleValidity.new_invalid(conditions.R_IS_NOT_NEGATIVE)
        elif not math.erfc(r) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        elif not (d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 2.0, "d1": 1.0, "d2": 4.0}, x=2.5, c=0.5, expected=0.0),
        FormulaTestCase.value(
            params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=1.0, c=0.0, expected=math.erf(1.0), rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"r": 2.0, "d1": 1.0, "d2": 4.0},
            x=2.25,
            c=0.0,
            expected=math.erfc(2.0) - math.erfc(2.25),
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"r": 2.0, "d1": 4.0, "d2": 4.0},
            x=-1.0,
            c=0.0,
            expected=-math.erf(1.0) - math.erf(2.0),
            rtol=1e-14,
        ),
        # c = 0.5 shifts x, so x = 9.5 gives erf(9) - erf(8), on the tail, where both values round to 1
        FormulaTestCase.value(
            params={"r": 8.0, "d1": 1.0, "d2": 4.0},
            x=9.5,
            c=0.5,
            expected=math.erfc(8.0) - math.erfc(9.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"r": -0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"r": 26.5, "d1": 1.0, "d2": 1.0}),  # 1 - erf is too small at the root
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 0.0, "d2": 1.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.interval_bounds(params={"r": 2.0, "d1": 1.0, "d2": 4.0}, expected=(1.0, 6.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ErrorFunctionPresentation(FormulaPresentation, formula=ErrorFunction):
    """This class declares what a reader sees of `ErrorFunction`."""

    param_presentations = (
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=r"The location of the root at $\c = 0$. If $\param{r} = 0$, there is no level, and the root is the "
            r"zero of $\operatorname{erf}$.",
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    expression = r"\operatorname{erf}(\x - \c) - \operatorname{erf}(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The error function erf minus a level, with 1 root, which is the zero of erf itself if the level is 0. The "
        "function rises in 1 smooth step, and is extremely flat on both sides of that step."
    )
    notes = (
        r"$\operatorname{erf}$ is the error function, $$\operatorname{erf}(\x) = \frac{2}{\sqrt{\pi}} \int_0^{\x} "
        r"e^{-t^2} \, dt.$$ It is odd, and rises from $-1$ to 1. For a large $\x$, $1 - \operatorname{erf}(\x)$ falls "
        r"about as $\frac{e^{-\x^2}}{\sqrt{\pi} \x}$.",
        root_moves_by_c_note(r"\param{r}"),
        offset_from_root_note(r"\param{r}"),
        r"Next to the root, the formula sums the Taylor series of $\operatorname{erf}$ about $\param{r}$ without its "
        r"constant term $\operatorname{erf}(\param{r})$, so that it keeps full precision there. Elsewhere, it "
        r"subtracts 2 values of $1 - \operatorname{erf}$, because $\operatorname{erf}$ itself rounds to 1 for a "
        r"large $\x$.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
