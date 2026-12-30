"""This formula is the parabolic cylinder function D minus a level, ``D_nu(x - c) - d``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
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
from sunnbear._core.utils.double_double import dd_sub_float, two_sum
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS, dd_parabolic_cylinder_d

# `dd_parabolic_cylinder_d` is verified for the orders from `_LOWEST_ORDER` to `_HIGHEST_ORDER`.
_LOWEST_ORDER = -30.0
_HIGHEST_ORDER = 40.0


class ParabolicCylinderFunctionDParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `ParabolicCylinderFunctionD`."""

    NU_IS_IN_VERIFIED_RANGE = (
        r"$-30 \le \param{nu} \le 40$, the range on which the computation of $D_{\param{nu}}$ is verified; at orders "
        "of about -70 and 80, it is no longer accurate"
    )
    A_IS_BELOW_B = r"$\param{a} < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"
    VALUES_AT_BOUNDS_ARE_WITHIN_LIMIT = (
        r"$|f| \le 10^{150}$ at both bounds, for $\c = 0$, so that $f$ stays far from overflow"
    )
    AT_POSITIVE_LEVELS_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$\param{d} = 0$ or $\param{d} \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )


class ParabolicCylinderFunctionD(Formula):
    """`ParabolicCylinderFunctionD` is ``D_nu(x - c) - d`` on ``[a, b]``.

    ``D_nu`` is the parabolic cylinder function D of the real order ``nu``: the solution of
    ``y'' = (x^2/4 - nu - 1/2)*y`` that falls to 0 for a large ``x``, where it behaves as ``x^nu*exp(-x^2/4)``.

    On the left, the behavior depends on ``nu``:

    - In general, the function's magnitude grows about as ``exp(x^2/4)``.
    - At an integer ``nu >= 0``, the function falls to 0 there too. ``D_0`` is the bell curve ``exp(-x^2/4)``.

    For ``nu > 0``, the function has waves in the middle.

    - ``nu`` is the order, from -30 to 40. Above 0, it sets the number of roots of ``D_nu``, which is ``nu`` rounded up
      to an integer. At 0 or below, ``D_nu`` is above 0 everywhere.
    - ``d`` is the level, of at least 0. If ``d = 0``, the roots are those of ``D_nu``. At a small positive level, a
      root lies on the flat tail on the right.
    - ``a`` and ``b`` are the bounds of the interval.

    A tuple is valid only when the function has opposite signs at both bounds, and is at most
    `HIGHEST_ABS_FUNCTION_VALUE` in size there. A nonzero ``d`` must be at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`,
    because f approaches ``-d`` on the right tail.

    ``c`` shifts x. The formula computes ``x - c`` as a double-double, so that it is exact, and subtracts ``d`` from a
    double-double value of ``D_nu``, because the 2 nearly cancel next to a root. f then has the right sign even at the
    floats next to a root.

    References:
        - NIST Digital Library of Mathematical Functions, §12.1 for the notation, in which ``D_nu(x)`` is
          ``U(-nu - 1/2, x)``, §12.2 for the differential equation, §12.9 for the behavior at a large ``x``, and §12.11
          for the zeros. https://dlmf.nist.gov/12.2
    """

    number = (2, 7, 7, 1)
    name = "Parabolic cylinder function D"
    stable_id = "ipqaa2x7"
    param_names = ("nu", "d", "a", "b")
    param_conditions = (ParabolicCylinderFunctionDParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, d: float, a: float, b: float) -> float:
        """Evaluate ``D_nu(x - c) - d``."""
        return dd_sub_float(dd_parabolic_cylinder_d(nu, two_sum(x, -c)), d).hi

    def interval_bounds(self, nu: float, d: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the waves, a root far out on the left tail, and a level on the right tail.

        - The waves: ``d = 0``, with ``nu`` from 0 to 30, ``a`` from -40 to -1 and ``b`` from 1 to 40. ``b`` stops at
          40, because a larger ``b`` hardly changes the difficulty.
        - A root far out on the left tail: ``d = 0``, with ``nu`` from 2^-500 to 2^-10, ``a`` from -40 to -10 and ``b``
          from -2 to 40. The difficulty has leveled off at 2^-500.
        - A level on the right tail: ``d`` from 2^-500 to 1, with ``nu`` from -30 to 0, ``a`` from -40 to -1 and ``b``
          from 8 to 2^40. The difficulty has nearly leveled off at a level of 2^-500.

        In the invalid tuples, the function has the same sign at both bounds, or a value at a bound that is too large.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", 0.0, 30.0, 0.1),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", -40.0, -1.0, 0.5),
                    ParamAxis("b", 1.0, 40.0, 0.5),
                ),
                n_tuples=380,
                summary=(
                    "The function has 1 to many roots on its waves. The interval reaches into the flat tail on the "
                    "right, in some test problems far into it. In most test problems, it also reaches into the growth "
                    "on the left. Beyond a few roots, more of them do not make the test problems harder, and neither "
                    "does an even longer tail."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", -500.0, -10.0, 10.0, ParamNotation.POW2),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("a", -40.0, -10.0, 0.5),
                    ParamAxis("b", -2.0, 40.0, 0.5),
                ),
                n_tuples=170,
                summary=(
                    "The function is nearly a bell curve, but it crosses 0 far out on the left tail. Left of that "
                    "root, it goes to minus infinity. A root even further out hardly changes the difficulty."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", -30.0, 0.0, 0.2),
                    ParamAxis("d", -500.0, 0.0, 5.0, ParamNotation.POW2),
                    ParamAxis("a", -40.0, -1.0, 0.5),
                    ParamAxis("b", 3.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=210,
                summary=(
                    "On the right, the function falls to a flat tail, and the root lies on that tail, in some test "
                    "problems far out. On the left, the function grows fast in most test problems. The wider the "
                    "interval, the harder the test problems. The order hardly changes the difficulty, and neither does "
                    "an even lower level."
                ),
            ),
        )

    def check_param_tuple_validity(self, nu: float, d: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ParabolicCylinderFunctionDParamConditions
        if not _LOWEST_ORDER <= nu <= _HIGHEST_ORDER:
            return ParamTupleValidity.new_invalid(conditions.NU_IS_IN_VERIFIED_RANGE)
        elif not a < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_BELOW_B)
        elif not self._has_opposite_signs_at_bounds(nu, d, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        elif not self._has_values_within_limit_at_bounds(nu, d, a, b):
            return ParamTupleValidity.new_invalid(conditions.VALUES_AT_BOUNDS_ARE_WITHIN_LIMIT)
        elif not (d == 0.0 or d >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS):
            return ParamTupleValidity.new_invalid(
                conditions.AT_POSITIVE_LEVELS_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT
            )
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # D_1(x) = x*exp(-x^2/4)
        FormulaTestCase.value(params={"nu": 1.0, "d": 0.0, "a": -4.0, "b": 8.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"nu": 1.0, "d": 0.0, "a": -4.0, "b": 8.0},
            x=2.0,
            c=0.0,
            expected=2.0 * math.exp(-1.0),
            rtol=1e-15,
        ),
        FormulaTestCase.value(
            params={"nu": 1.0, "d": 0.0, "a": -4.0, "b": 8.0},
            x=-3.0,
            c=1.0,
            expected=-4.0 * math.exp(-4.0),
            rtol=1e-15,
        ),
        # D_0(x) = exp(-x^2/4)
        FormulaTestCase.value(
            params={"nu": 0.0, "d": 0.125, "a": -1.0, "b": 64.0},
            x=1.0,
            c=-1.0,
            expected=math.exp(-1.0) - 0.125,
            rtol=1e-15,
        ),
        FormulaTestCase.value(params={"nu": 0.0, "d": 0.125, "a": -1.0, "b": 1e6}, x=1e6, c=0.0, expected=-0.125),
        # D_(-1)(x) = sqrt(pi/2)*exp(x^2/4)*erfc(x/sqrt(2))
        FormulaTestCase.value(
            params={"nu": -1.0, "d": 0.125, "a": -8.0, "b": 64.0},
            x=-2.0,
            c=0.0,
            expected=math.sqrt(0.5 * math.pi) * math.exp(1.0) * math.erfc(-math.sqrt(2.0)) - 0.125,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"nu": -30.5, "d": 0.125, "a": -8.0, "b": 64.0}),
        FormulaTestCase.invalid(params={"nu": 40.5, "d": 0.0, "a": -8.0, "b": 20.0}),
        FormulaTestCase.invalid(params={"nu": 1.0, "d": 0.0, "a": 8.0, "b": -4.0}),
        FormulaTestCase.invalid(params={"nu": -1.0, "d": -0.125, "a": -8.0, "b": 64.0}),  # a level below 0
        FormulaTestCase.invalid(params={"nu": -1.0, "d": 1e-305, "a": -8.0, "b": 64.0}),  # too low a level
        FormulaTestCase.invalid(params={"nu": 1.0, "d": 0.0, "a": -4.0, "b": 60.0}),  # f is 0 on the right tail
        FormulaTestCase.invalid(params={"nu": 3.0, "d": 0.0, "a": -60.0, "b": 8.0}),  # f is 0 on the left tail
        FormulaTestCase.invalid(params={"nu": 0.5, "d": 0.0, "a": -40.0, "b": 8.0}),  # f is too large on the left
        FormulaTestCase.invalid(params={"nu": -1.0, "d": 0.125, "a": -40.0, "b": 64.0}),
        FormulaTestCase.invalid(params={"nu": 0.0, "d": 0.0, "a": -4.0, "b": 8.0}),  # D_0 has no root
        FormulaTestCase.invalid(params={"nu": 0.5, "d": 0.0, "a": -60.0, "b": 8.0}),  # D_nu overflows on the left
        FormulaTestCase.interval_bounds(params={"nu": 1.0, "d": 0.0, "a": -4.0, "b": 8.0}, expected=(-4.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ParabolicCylinderFunctionDPresentation(FormulaPresentation, formula=ParabolicCylinderFunctionD):
    """This class declares what a reader sees of `ParabolicCylinderFunctionD`."""

    param_presentations = (
        ParamPresentation(
            "nu",
            latex_symbol=r"\nu",
            meaning=(
                r"The order of $D_{\param{nu}}$. Above 0, it sets the number of roots of $D_{\param{nu}}$, which is "
                r"$\param{nu}$ rounded up to an integer. At 0 or below, $D_{\param{nu}}$ has no roots."
            ),
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The level. If $\param{d} = 0$, the roots are those of $D_{\param{nu}}$ itself.",
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = r"D_{\param{nu}}(\x - \c) - \param{d}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The parabolic cylinder function D of a real order, minus a level. On the right, the function falls to a flat "
        "tail. On the left, it in general grows faster than an exponential. For an order above 0, it has waves in "
        "between."
    )
    notes = (
        r"$D_{\param{nu}}$ is the solution of $y'' = \left(\frac{\x^2}{4} - \param{nu} - \frac{1}{2}\right) y$ that "
        r"falls to 0 for a large $\x$, where it is about $\x^{\param{nu}} e^{-\x^2 / 4}$.",
        r"On the left, the magnitude of $D_{\param{nu}}$ grows about as $e^{\x^2 / 4}$, except if $\param{nu}$ is an "
        "integer of at least 0.",
        r"If $\param{nu}$ is an integer of at least 0, the function falls to 0 on the left too, and describes a state "
        "of a particle in a bowl-shaped well, the harmonic oscillator of quantum mechanics. $D_0$ is the bell curve "
        r"$e^{-\x^2 / 4}$.",
        r"Just above $\param{nu} = 0$, the function is nearly that bell curve, but it has 1 root on the left tail. The "
        r"closer $\param{nu}$ is to 0, the further left the root lies.",
        every_root_moves_by_c_note(),
        r"$\x - \c$ is computed exactly, as the sum of 2 floats, and the level is subtracted from a value of "
        r"$D_{\param{nu}}$ that has more correct digits than a float holds. $f$ therefore has the right sign even at "
        "the floats next to a root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
