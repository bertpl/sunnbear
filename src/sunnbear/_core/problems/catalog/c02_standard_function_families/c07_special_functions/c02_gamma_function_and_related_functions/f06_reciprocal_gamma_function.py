"""This formula is the reciprocal of the gamma function minus a level, ``1/Gamma(x - c) - d``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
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
from sunnbear._core.utils.double_double import DoubleDouble, dd_sub_float, two_sum
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    dd_reciprocal_gamma,
    gamma_function,
)


class ReciprocalGammaFunctionParamConditions(ParamConditionsEnum):
    """`ReciprocalGammaFunctionParamConditions` holds the conditions on the parameters of `ReciprocalGammaFunction`."""

    A_IS_BELOW_B = r"$\param{a} < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at $\param{a}$ and $\param{b}$, for $\c = 0$"
    FUNCTION_VALUES_ARE_WITHIN_LIMIT = (
        r"$|f| \le 10^{150}$ for every $\c$ of the benchmark, so that $f$ stays far from overflow"
    )
    FUNCTION_IS_NONZERO_ON_TAIL = (
        r"$\frac{1}{\Gamma(\param{b} + 1)} \ge 2^{-1000}$ or $|\param{d}| \ge 2^{-1000}$, so that $f$ does not "
        "underflow to 0 on the tail or next to the root"
    )


class ReciprocalGammaFunction(Formula):
    """`ReciprocalGammaFunction` is ``1/Gamma(x - c) - d`` on ``[a, b]``.

    ``1/Gamma`` has no poles. It has a simple zero at 0 and at each negative integer, and the waves between those zeros
    grow faster than any exponential to the left.

    Right of 0, it rises to a hump of 1.13 at 1.46, and then falls to 0 faster than any exponential.

    - ``d`` is the level. If ``d = 0``, the roots are the zeros of ``1/Gamma``. At a small positive level, the root lies
      on the tail right of the hump. A high level crosses only the waves that are higher than the level.
    - ``a`` and ``b`` are the bounds of the interval.

    A tuple is valid only when the function has opposite signs at both bounds.

    ``c`` shifts x. The formula computes ``x - c`` as a double-double, so that the distance from ``x - c`` to a zero is
    exact, and subtracts ``d`` from a double-double value of ``1/Gamma``, because the 2 nearly cancel next to a root.

    References:
        - NIST Digital Library of Mathematical Functions, §5.2(i). https://dlmf.nist.gov/5.2
    """

    number = (2, 7, 2, 6)
    name = "Reciprocal gamma function"
    stable_id = "t0xin9wp"
    param_names = ("d", "a", "b")
    param_conditions = (ReciprocalGammaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, a: float, b: float) -> float:
        """Evaluate ``1/Gamma(x - c) - d``."""
        return dd_sub_float(dd_reciprocal_gamma(two_sum(x, -c)), d).hi

    def interval_bounds(self, d: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: the root at 0, many roots, a level on the tail, and a level across the waves.

        - The root at 0: ``d = 0``, with ``a`` from -0.95 to -0.05 and ``b`` from 2 to 160.
        - Many roots: ``d = 0``, with ``a`` from -90 to -2 and ``b`` from 1 to 96, because a larger ``b`` hardly changes
          the difficulty.
        - A level on the tail: ``d`` from 2^-40 to 1/2, with ``a`` at 1 or 2 and ``b`` from 4 to 2^30.
        - A level across the waves: ``d`` from 2 to 2^40, with ``a`` from -40 to -3 and ``b`` from 2 to 2^30.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", -0.95, -0.05, 0.05),
                    ParamAxis("b", 2.0, 160.0, 2.0),
                ),
                n_tuples=90,
                summary=(
                    "The interval holds only the root at 0, and can end far out on the tail, where the function falls "
                    "to 0 extremely fast. The further right it ends, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", -90.0, -2.0, 0.4),
                    ParamAxis("b", 1.0, 96.0, 1.0),
                ),
                n_tuples=120,
                summary=(
                    "The interval holds 3 or more roots, on waves that grow extremely fast to the left. An interval "
                    "that reaches even further right hardly changes the difficulty."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -40.0, -1.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", 1.0, 2.0, 1.0),
                    ParamAxis("b", 2.0, 30.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=165,
                summary=(
                    "The level lies above 0, in some test problems extremely close to 0, so the root lies on the "
                    "tail, where the function gets nearly flat. The wider the interval, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", 1.0, 40.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", -40.0, -3.0, 0.2),
                    ParamAxis("b", 1.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "Only the highest waves, far to the left, rise above the level. Compared with those waves, the "
                    "function is nearly flat on the rest of the interval. The wider the interval, the harder the test "
                    "problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, d: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ReciprocalGammaFunctionParamConditions
        if not a < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_BELOW_B)

        # ``|f|`` can be largest on a wave inside the interval, where the search for the c-range does not check it.
        #
        # The c-range ends where f no longer has opposite signs at the bounds, and f changes its sign at a bound once a
        # root reaches it. ``c`` therefore moves ``x - c`` at most 1 further left among the waves left of 0 that are
        # higher than the hump of 1.13, and at most 1 further right for ``d = 0``.
        #
        # So 2 values show whether f stays within its limits for every ``c``:
        #
        # - on the left, ``Gamma(2 - a)/pi + |d|``: ``|1/Gamma(y)|`` is ``|sin(pi*y)|*Gamma(1 - y)/pi``, so from
        #   ``y = a - 1`` to 0 it is at most ``Gamma(2 - a)/pi``. Right of 0, it is at most 1.13;
        # - on the tail, the larger one of ``1/Gamma(b + 1)`` and ``|d|``, because f approaches ``-d`` there.
        abs_value_on_left = gamma_function(2.0 - min(a, 0.0)) / math.pi + abs(d)
        abs_value_on_tail = max(abs(dd_reciprocal_gamma(DoubleDouble(b + 1.0, 0.0)).hi), abs(d))
        if not abs_value_on_left <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_WITHIN_LIMIT)
        elif not abs_value_on_tail >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_TAIL)
        elif not self._has_opposite_signs_at_bounds(d, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"d": 0.0, "a": -0.5, "b": 4.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"d": 0.0, "a": -0.5, "b": 4.0}, x=0.25, c=0.25, expected=0.0),
        # Gamma(4) = 3!, and Gamma(-1/2) = -2*sqrt(pi)
        FormulaTestCase.value(params={"d": 0.0, "a": -0.5, "b": 4.0}, x=4.0, c=0.0, expected=1.0 / 6.0, rtol=1e-15),
        FormulaTestCase.value(
            params={"d": 0.0, "a": -0.5, "b": 4.0}, x=-0.5, c=0.0, expected=-0.5 / math.sqrt(math.pi), rtol=1e-15
        ),
        # 1/Gamma(4) - 1/8 = 1/24
        FormulaTestCase.value(params={"d": 0.125, "a": 1.0, "b": 64.0}, x=5.0, c=1.0, expected=1.0 / 24.0, rtol=1e-15),
        FormulaTestCase.value(params={"d": 0.125, "a": 1.0, "b": 1e6}, x=1e6, c=0.0, expected=-0.125),
        FormulaTestCase.invalid(params={"d": 0.0, "a": -96.5, "b": 1.0}),  # f gets too large on the left
        FormulaTestCase.invalid(params={"d": 0.0, "a": -0.5, "b": 170.0}),  # f gets too small on the tail
        FormulaTestCase.invalid(params={"d": 1e-305, "a": 1.0, "b": 1e3}),  # f gets too small on the tail, near -d
        FormulaTestCase.invalid(params={"d": 0.0, "a": 4.0, "b": -0.5}),
        FormulaTestCase.invalid(params={"d": 0.0, "a": -1.5, "b": 4.0}),  # 2 roots, and f is positive at both bounds
        FormulaTestCase.invalid(params={"d": 2.0, "a": 1.0, "b": 4.0}),  # the level lies above the hump
        FormulaTestCase.interval_bounds(params={"d": 0.0, "a": -0.5, "b": 4.0}, expected=(-0.5, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ReciprocalGammaFunctionPresentation(FormulaPresentation, formula=ReciprocalGammaFunction):
    """This class declares what a reader sees of `ReciprocalGammaFunction`."""

    param_presentations = (
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The level. If $\param{d} = 0$, the roots are those of $\frac{1}{\Gamma}$ itself, at 0 and at every "
                "negative integer."
            ),
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = r"\frac{1}{\Gamma(\x - \c)} - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The reciprocal of the gamma function, minus a level. It has no poles: where the gamma function has a pole, "
        "the reciprocal is 0. Its waves grow extremely fast to the left. Right of a hump, the function falls faster "
        "than any exponential to a flat tail."
    )
    notes = (
        every_root_moves_by_c_note(),
        r"$\x - \c$ is computed exactly, as the sum of 2 floats, and the level is subtracted from a value of "
        r"$\frac{1}{\Gamma}$ with about 75 correct bits, so that $f$ keeps full precision next to every root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
