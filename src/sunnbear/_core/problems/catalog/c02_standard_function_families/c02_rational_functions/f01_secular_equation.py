"""This formula is the secular equation ``1 + c`` plus the sum of ``w/(i - x)``, with poles at ``i = 0 .. n - 1``."""

import math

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

# The poles at 1, 2, ... lie this far right of those integers, so that no float lies on a pole.
_POLE_OFFSET = 2.0**-60


class SecularEquationParamConditions(ParamConditionsEnum):
    """`SecularEquationParamConditions` holds the conditions on the parameters of `SecularEquation`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n}$ is an integer of at least 2"
    W_IS_POSITIVE = r"$\param{w} > 0$"
    BOUNDS_LIE_BETWEEN_OUTER_POLES_AND_NOT_ON_A_POLE = (
        r"$0 < \param{a} < \param{b} < \param{n} - 1$, and neither $\param{a}$ nor $\param{b}$ is an integer, so that "
        "no bound lies at a pole"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at $\param{a}$ and $\param{b}$ for $\c = 0$"


class SecularEquation(Formula):
    """`SecularEquation` is ``1 + c`` plus the sum of ``w/(i - x)`` over ``i = 0 .. n - 1``, on ``[a, b]``.

    The eigenvalues of a diagonal matrix plus a rank-1 matrix are the roots of a secular equation, whose poles are the
    diagonal entries. Here these are 0 to ``n - 1``, and every entry of the rank-1 matrix is ``w``.

    The function increases between every 2 neighboring poles, from minus infinity to infinity, so it has 1 root there.
    At a pole it changes sign too, but it has no root there, and bisection can converge to a pole.

    - ``n`` is the number of poles, an integer of at least 2.
    - ``w`` is the weight of every pole, above 0. The smaller it is, the closer each root lies to the pole on its left.
      The poles share 1 weight and are evenly spaced, because ``w`` alone already sets how close the roots lie to the
      poles.
    - ``a`` and ``b`` are the bounds of the interval. They lie between the first and the last pole, and neither is an
      integer.

    A tuple is valid only when the function has opposite signs at ``a`` and ``b`` at ``c = 0``.

    ``c`` adds to the function value, because where ``a`` is small, a shift of x would move the pole at 0 into the
    interval.

    The poles at 1 to ``n - 1`` lie 2^-60 (`_POLE_OFFSET`) right of those integers, where no float lies. The pole at 0
    needs no offset, because it lies outside the interval. So the function never divides by 0 on the interval.

    References:
        - Golub, G. H. (1973). Some modified matrix eigenvalue problems. SIAM Review 15(2), 318-334.
          https://doi.org/10.1137/1015032
    """

    number = (2, 2, 1)
    name = "Secular equation"
    stable_id = "wl1yxlq7"
    param_names = ("n", "w", "a", "b")
    param_conditions = (SecularEquationParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, w: float, a: float, b: float) -> float:
        """Evaluate ``1 + c`` plus the sum of ``w/(i - x)``, with the poles at 1 to ``n - 1`` moved right.

        Each of those poles moves by `_POLE_OFFSET`. ``a`` and ``b`` set only the interval.
        """
        # i + _POLE_OFFSET would round to i, so the offset is added to i - x, which is exact for an x next to i
        sum_over_shifted_poles = 0.0
        for i in range(int(n) - 1, 0, -1):
            sum_over_shifted_poles += w / ((i - x) + _POLE_OFFSET)
        return 1.0 + c + sum_over_shifted_poles - w / x

    def interval_bounds(self, n: float, w: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a root next to a pole, a root between 2 poles, and an interval across poles.

        - Next to a pole: the interval lies between the poles at 0 and 1, and ``w`` goes down to 2^-60, which puts the
          root about 2^-60 from the pole at 0. Tuples with ``a`` right of the root are invalid.
        - Between 2 poles: ``n = 4``, with ``w`` from 2^-4 to 2^4. As ``w`` grows, the root nears a fixed x between the
          poles at 0 and 1, because the terms of the poles then outweigh the constant 1. Tuples with ``a`` right of the
          root are invalid here too.
        - Across poles: ``n = 64``, with ``a`` from 2^-44 to 2^-2. The test problems get harder as ``a`` nears the pole
          at 0. ``b`` runs from 1.5 to 61.5 in steps of 2.4, so it is never an integer. In the invalid tuples, ``a``
          lies right of the first root, or ``w`` is at least 1/4 and the function is still negative at ``b``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("w", -60.0, -4.0, 2.0, ParamNotation.POW2),
                    ParamAxis("a", -80.0, -5.0, 5.0, ParamNotation.POW2),
                    ParamAxis("b", 0.1, 0.9, 0.2),
                ),
                n_tuples=200,
                summary=(
                    "The root lies close to a pole, in some test problems extremely close. The closer to the pole, the "
                    "harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 4.0, 4.0, 1.0),
                    ParamAxis("w", -4.0, 4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", -12.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.5, 0.9, 0.1),
                ),
                n_tuples=100,
                summary="The root lies in the gap between 2 neighboring poles, not extremely close to either.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 64.0, 64.0, 1.0),
                    ParamAxis("w", -20.0, 2.0, 2.0, ParamNotation.POW2),
                    ParamAxis("a", -44.0, -2.0, 2.0, ParamNotation.POW2),
                    ParamAxis("b", 1.5, 61.5, 2.4),
                ),
                n_tuples=300,
                summary=(
                    "The interval holds from 1 to many poles, which alternate with roots. The function also changes "
                    "sign at every pole, and a solver can end there."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, w: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SecularEquationParamConditions
        if not (n >= 2.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        elif not w > 0.0:
            return ParamTupleValidity.new_invalid(conditions.W_IS_POSITIVE)
        elif not (0.0 < a < b < n - 1.0 and a != math.floor(a) and b != math.floor(b)):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_LIE_BETWEEN_OUTER_POLES_AND_NOT_ON_A_POLE)
        elif not self._has_opposite_signs_at_bounds(n, w, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at x = 1/2, the terms of the poles at 0 and 1 cancel
        FormulaTestCase.value(params={"n": 2.0, "w": 0.25, "a": 0.125, "b": 0.75}, x=0.5, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"n": 2.0, "w": 0.25, "a": 0.125, "b": 0.75}, x=0.5, c=0.5, expected=1.5),
        # 1 - 0.25/0.25 + 0.25/0.75 + 0.25/1.75
        FormulaTestCase.value(
            params={"n": 3.0, "w": 0.25, "a": 0.125, "b": 0.75}, x=0.25, c=0.0, expected=1.0 / 3.0 + 1.0 / 7.0
        ),
        # x is the lowest eigenvalue of the matrix [[w, w], [w, 1 + w]] at w = 1/2
        FormulaTestCase.value(
            params={"n": 2.0, "w": 0.5, "a": 0.125, "b": 0.75}, x=1.0 - math.sqrt(0.5), c=0.0, expected=0.0
        ),
        # the term of the pole at 1 is w*2^60 at x = 1, and the other terms are too small to change the rounded sum
        FormulaTestCase.value(params={"n": 3.0, "w": 0.25, "a": 0.125, "b": 1.5}, x=1.0, c=0.0, expected=2.0**58),
        FormulaTestCase.invalid(params={"n": 1.0, "w": 0.25, "a": 0.125, "b": 0.75}),  # b beyond the last pole
        FormulaTestCase.invalid(params={"n": 2.5, "w": 0.25, "a": 0.125, "b": 0.75}),
        FormulaTestCase.invalid(params={"n": 2.0, "w": 0.0, "a": 0.125, "b": 0.75}),
        FormulaTestCase.invalid(params={"n": 2.0, "w": 0.25, "a": 0.0, "b": 0.75}),  # a on a pole
        FormulaTestCase.invalid(params={"n": 4.0, "w": 0.25, "a": 1.0, "b": 2.5}),  # a on a pole
        FormulaTestCase.invalid(params={"n": 4.0, "w": 0.25, "a": 0.125, "b": 2.0}),  # b on a pole
        FormulaTestCase.invalid(params={"n": 2.0, "w": 0.25, "a": 0.5, "b": 0.75}),  # the root left of a
        FormulaTestCase.interval_bounds(params={"n": 2.0, "w": 0.25, "a": 0.125, "b": 0.75}, expected=(0.125, 0.75)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SecularEquationPresentation(FormulaPresentation, formula=SecularEquation):
    """This class declares what a reader sees of `SecularEquation`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of poles."),
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning="The weight of every pole. The smaller it is, the closer each root lies to a pole.",
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = r"1 + \c - \frac{\param{w}}{\x} + \sum_{i=1}^{\param{n} - 1} \frac{\param{w}}{i + 2^{-60} - \x}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The secular equation of a matrix eigenvalue problem, with evenly spaced poles and a root between every 2 "
        "neighboring poles. For a small weight, each root lies next to a pole."
    )
    notes = (
        r"The poles lie at 0 and at $i + 2^{-60}$ for $i = 1, 2, \ldots, \param{n} - 1$. The shift by $2^{-60}$ keeps "
        "every float off the shifted poles, because $f$ would divide by 0 there.",
        r"At $\c = 0$, and without the shift of the poles by $2^{-60}$, the roots of $f$ are the eigenvalues of the "
        r"diagonal matrix with the entries $0, 1, \ldots, \param{n} - 1$ plus the matrix whose entries all equal "
        r"$\param{w}$.",
        r"$f$ also changes sign at every pole, where it has no root.",
        r"$\c$ adds to the value of $f$, because a shift of $\x$ would move the pole at 0 into the interval.",
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
