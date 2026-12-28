"""This formula is the Barnes G function ``G(x - c)``, on an interval with 1 or more of its zeros."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.double_double import DoubleDouble, two_sum
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE, dd_barnes_g_function


class BarnesGFunctionParamConditions(ParamConditionsEnum):
    """`BarnesGFunctionParamConditions` holds the conditions on the parameters of `BarnesGFunction`."""

    N_IS_NON_NEGATIVE_INTEGER = r"$\param{n}$ is an integer of at least 0"
    DISTANCES_ARE_IN_RANGE = r"$0 < \param{d1} < 1$ and $\param{d2} > 0$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f$ has opposite signs at both bounds, for $\c = 0$; if the interval holds only 1 root, $\param{n}$ is then "
        "even"
    )
    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$|f| \le 10^{150}$ for every $\c$ of the benchmark, because some solvers square the function's values"
    )


class BarnesGFunction(Formula):
    """`BarnesGFunction` is ``G(x - c)`` on ``[-n - d1, -n + d2]``, with ``G`` the Barnes G function.

    The Barnes G function has no poles, and ``G(x + 1) = Gamma(x)*G(x)``. At a positive integer, its value is a product
    of factorials. It grows even faster than the gamma function.

    ``G`` has a zero at 0 and at each negative integer. The zero at ``-n`` has the order ``n + 1``, so each next zero
    to the left is flatter. ``G`` changes its sign only at the zeros of an odd order, where ``n`` is even.

    - ``n`` picks the leftmost zero in the interval, ``-n``.
    - ``d1`` is the distance from that zero to the lower bound. It is below 1, so that no zero further left lies in the
      interval.
    - ``d2`` is the distance from that zero to the upper bound. If ``d2 > 1``, the interval holds more zeros.

    A tuple is valid only when the function has opposite signs at both bounds.

    ``c`` shifts x, so the leftmost root lies at ``x = -n + c``. The formula computes ``x - c`` as a double-double, so
    that the distance from ``x - c`` to a zero is exact.

    References:
        - NIST Digital Library of Mathematical Functions, §5.17. https://dlmf.nist.gov/5.17
    """

    number = (2, 7, 2, 5)
    name = "Barnes G function"
    stable_id = "fk5n7oa1"
    param_names = ("n", "d1", "d2")
    param_conditions = (BarnesGFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d1: float, d2: float) -> float:
        """Evaluate ``G(x - c)``."""
        return dd_barnes_g_function(two_sum(x, -c)).hi

    def interval_bounds(self, n: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-n - d1, -n + d2]``."""
        return (-n - d1, -n + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 flat root, and several roots.

        - 1 flat root: the even ``n`` from 2 to 14, with ``d1`` and ``d2`` from 0.05 to 0.95. The difficulty rises with
          ``n`` in steps, but hardly rises beyond ``n = 10``.
        - Several roots: ``n`` from 0 to 14, with ``d1`` from 0.05 to 0.95 and ``d2`` from 1 to 34. The test problems
          also have difficulties between those that the even ``n`` give in the recipe with 1 flat root, so this recipe
          has more tuples.

        In the invalid tuples of the recipe with several roots, the function has the same sign at both bounds, or
        ``|f|`` can exceed `HIGHEST_ABS_FUNCTION_VALUE` for a ``c`` of the c-range.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 2.0, 14.0, 2.0),
                    ParamAxis("d1", 0.05, 0.95, 0.05),
                    ParamAxis("d2", 0.05, 0.95, 0.05),
                ),
                n_tuples=110,
                summary=(
                    "The interval holds 1 root, which is flat. The further left it lies, the flatter it is, and the "
                    "harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 14.0, 1.0),
                    ParamAxis("d1", 0.05, 0.95, 0.05),
                    ParamAxis("d2", 1.0, 34.0, 0.1),
                ),
                n_tuples=650,
                summary=(
                    "The interval holds 1 or more roots, which range from the simple root at 0 to very flat ones far "
                    "to the left, and it may end where the function grows extremely fast."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = BarnesGFunctionParamConditions
        if not (n >= 0.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_NON_NEGATIVE_INTEGER)
        elif not (0.0 < d1 < 1.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_IN_RANGE)

        # ``|f|`` can be largest at a peak inside the interval, where the search for the c-range does not check it.
        #
        # The c-range ends where f no longer has opposite signs at the bounds, and f is 0 at the lower bound once a zero
        # of ``G`` reaches it. ``c`` therefore moves ``x - c`` out of the interval by less than 1.
        #
        # So 2 values show whether f stays within the limit for every ``c``:
        #
        # - on the left, ``|G|`` near its peak between the 2 neighboring integers around ``a - 1``. Where ``|G|`` nears
        #   the limit, the peak between 2 neighboring integers is higher than every peak further right, and lies about
        #   1/3 above the lower integer;
        # - on the right, ``G(b + 1)``, because ``G`` rises from 2.56 on, and is at most 1.08 between 0 and 2.56. Where
        #   ``b + 1`` is below 0, the value on the left decides.
        a, b = self.interval_bounds(n, d1, d2)
        value_on_left = dd_barnes_g_function(DoubleDouble(math.floor(a - 1.0) + 1.0 / 3.0, 0.0)).hi
        value_on_right = dd_barnes_g_function(DoubleDouble(b + 1.0, 0.0)).hi
        if not max(abs(value_on_left), abs(value_on_right)) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        elif not self._has_opposite_signs_at_bounds(n, d1, d2):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 0.0, "d1": 0.5, "d2": 8.0}, x=0.0, c=0.0, expected=0.0),
        # G(5) = 1!*2!*3!, and G(6) = 1!*2!*3!*4!
        FormulaTestCase.value(params={"n": 0.0, "d1": 0.5, "d2": 8.0}, x=5.0, c=0.0, expected=12.0, rtol=1e-15),
        FormulaTestCase.value(params={"n": 0.0, "d1": 0.5, "d2": 8.0}, x=7.0, c=1.0, expected=288.0, rtol=1e-15),
        # G(-3/2) = G(1/2)/(Gamma(-3/2)*Gamma(-1/2)), with Gamma(-3/2)*Gamma(-1/2) = -8*pi/3
        FormulaTestCase.value(
            params={"n": 2.0, "d1": 0.5, "d2": 0.5},
            x=-1.5,
            c=0.0,
            expected=-3.0 * 0.6032442812094465 / (8.0 * math.pi),
            rtol=1e-14,
        ),
        # next to the zero at -2, which has the order 3, G(-2 + u) is about -2*u^3
        FormulaTestCase.value(
            params={"n": 2.0, "d1": 0.5, "d2": 0.5}, x=-2.0 + 2.0**-40, c=0.0, expected=-(2.0**-119), rtol=1e-11
        ),
        FormulaTestCase.invalid(params={"n": -1.0, "d1": 0.5, "d2": 2.0}),
        FormulaTestCase.invalid(params={"n": 0.5, "d1": 0.25, "d2": 0.75}),
        FormulaTestCase.invalid(params={"n": 0.0, "d1": 0.0, "d2": 0.5}),  # the zero at 0 on the lower bound
        FormulaTestCase.invalid(params={"n": 0.0, "d1": 1.0, "d2": 0.5}),  # the zero at -1 on the lower bound
        FormulaTestCase.invalid(params={"n": 0.0, "d1": 0.5, "d2": 0.0}),  # the zero at 0 on the upper bound
        FormulaTestCase.invalid(params={"n": 2.0, "d1": 0.5, "d2": 1.0}),  # the zero at -1 on the upper bound
        FormulaTestCase.invalid(
            params={"n": 1.0, "d1": 0.5, "d2": 0.5}
        ),  # a zero of an even order, with no change of sign
        FormulaTestCase.invalid(params={"n": 20.0, "d1": 0.5, "d2": 0.5}),  # f gets too large on the left
        FormulaTestCase.invalid(params={"n": 1e9, "d1": 0.5, "d2": 0.5}),  # G overflows on the left
        FormulaTestCase.invalid(params={"n": 0.0, "d1": 0.5, "d2": 21.0}),  # f gets too large on the right
        FormulaTestCase.interval_bounds(params={"n": 4.0, "d1": 0.25, "d2": 6.5}, expected=(-4.25, 2.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BarnesGFunctionPresentation(FormulaPresentation, formula=BarnesGFunction):
    """This class declares what a reader sees of `BarnesGFunction`."""

    param_presentations = (
        ParamPresentation(
            "n", latex_symbol="n", meaning=r"Picks the root at $-\param{n}$, which has order $\param{n} + 1$."
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from that root to the lower bound."),
        ParamPresentation(
            "d2",
            latex_symbol="d_2",
            meaning=(
                r"The distance from that root to the upper bound. If $\param{d2} > 1$, the interval holds more roots."
            ),
        ),
    )
    expression = r"G(\x - \c)"
    interval = r"[-\param{n} - \param{d1}, -\param{n} + \param{d2}]"
    summary = (
        "The Barnes G function, which grows even faster than the gamma function, and has a root at 0 and at every "
        "negative integer, each flatter than the one on its right. The interval holds 1 or more of these roots."
    )
    notes = (
        r"$G$ is the function without poles that has $G(\x + 1) = \Gamma(\x) G(\x)$ and $G(1) = 1$. At an integer $k > "
        r"1$, it is the product of the factorials from $1!$ to $(k - 2)!$.",
        r"The root at 0 is a simple root, the one at $-1$ a double root, the one at $-2$ a triple root, and so on. The "
        r"function changes sign only at the roots of an odd order.",
        every_root_moves_by_c_note(),
        r"$\x - \c$ is computed exactly, as the sum of 2 floats, so that $f$ keeps full precision next to every root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
