"""This formula is the parabolic cylinder function V, ``V(alpha, x - c)``."""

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
from sunnbear._core.utils.double_double import two_sum
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    LOWEST_ABS_FUNCTION_VALUE,
    dd_parabolic_cylinder_v,
)

# `dd_parabolic_cylinder_v` is verified for the orders from `_LOWEST_ORDER` to `_HIGHEST_ORDER`.
_LOWEST_ORDER = -40.0
_HIGHEST_ORDER = 30.0


class ParabolicCylinderFunctionVParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `ParabolicCylinderFunctionV`."""

    ALPHA_IS_IN_VERIFIED_RANGE = (
        r"$-40 \le \param{alpha} \le 30$, the range on which the computation of $V$ is verified; at orders of about "
        "-80 and 70, it is no longer accurate"
    )
    FUNCTION_HAS_ROOT = (
        r"if $\param{alpha} \ge 0$, it lies strictly between an odd integer and the next even one, such as between 1 "
        r"and 2 or between 3 and 4: the function then has 1 root, and at every other $\param{alpha} \ge 0$, integers "
        "included, the function is above 0 everywhere"
    )
    A_IS_BELOW_B = r"$\param{a} < \param{b}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at both bounds, for $\c = 0$"
    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$10^{-150} \le |f| \le 10^{150}$ at both bounds, for $\c = 0$, because some solvers square the function's "
        "values"
    )


class ParabolicCylinderFunctionV(Formula):
    """`ParabolicCylinderFunctionV` is ``V(alpha, x - c)`` on ``[a, b]``.

    ``V(alpha, x)`` is the parabolic cylinder function V of the real order ``alpha``, which the literature calls ``a``.
    It is a solution of ``y'' = (x^2/4 + alpha)*y`` that grows as ``sqrt(2/pi)*x^(alpha - 1/2)*exp(x^2/4)`` for a large
    ``x``.

    Other solutions grow in the same way; the reference gives the value and the slope at 0 that define ``V``.

    On the left, ``V`` goes to plus or minus infinity just as fast as on the right, except at an integer ``alpha``,
    where ``V`` falls to 0. For ``alpha < 0``, the function has waves in the middle.

    - ``alpha`` is the order, from -40 to 30. Below 0, it sets the number of roots, which is ``-alpha`` rounded up to an
      integer.
    - ``a`` and ``b`` are the bounds of the interval.

    A tuple is valid only when the function has opposite signs at both bounds:

    - For ``alpha < 0``, the function always has a root.
    - For ``alpha >= 0``, ``y''`` has the sign of ``y``, so the function has at most 1 root. It has that root only where
      it goes to minus infinity on the left: strictly between an odd integer and the next even one.

    ``c`` shifts x. The formula computes ``x - c`` and ``V`` as double-doubles, so that f has the right sign even at
    the floats next to a root.

    References:
        - NIST Digital Library of Mathematical Functions, §12.2 for the differential equation and the values at 0, and
          §12.9 for the behavior at a large ``x``. https://dlmf.nist.gov/12.2
    """

    number = (2, 7, 7, 2)
    name = "Parabolic cylinder function V"
    stable_id = "vmdtw9gq"
    param_names = ("alpha", "a", "b")
    param_conditions = (ParabolicCylinderFunctionVParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, alpha: float, a: float, b: float) -> float:
        """Evaluate ``V(alpha, x - c)``."""
        return dd_parabolic_cylinder_v(alpha, two_sum(x, -c)).hi

    def interval_bounds(self, alpha: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the waves, 1 root between 2 steep sides, and a root far out on the left tail.

        - The waves: ``alpha`` from -30 to 0, with ``a`` from -40 to -1 and ``b`` from 1 to 40.
        - 1 root between 2 steep sides: ``alpha`` from 1 to 30, with ``a`` from -40 to -1 and ``b`` from 1 to 40.
        - A root far out on the left tail: ``alpha`` from -2^-10 to -2^-500, with ``a`` from -40 to -10 and ``b`` from 0
          to 40.

        In the invalid tuples, the function has the same sign at both bounds, or a value at a bound that is too large or
        too small to be squared.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("alpha", -30.0, 0.0, 0.1),
                    ParamAxis("a", -40.0, -1.0, 0.5),
                    ParamAxis("b", 1.0, 40.0, 0.5),
                ),
                n_tuples=330,
                summary=(
                    "The function has 1 to many roots on its waves in the middle. It grows extremely fast on the right "
                    "of the waves and, in most test problems, on the left of them too. Beyond a few roots, more of "
                    "them do not make the test problems harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("alpha", 1.0, 30.0, 0.1),
                    ParamAxis("a", -40.0, -1.0, 0.5),
                    ParamAxis("b", 1.0, 40.0, 0.5),
                ),
                n_tuples=340,
                summary=(
                    "The function rises from minus infinity to plus infinity, and its only root lies on the much "
                    "flatter part in the middle. The difficulty hardly rises beyond an order of about 20."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("alpha", -500.0, -10.0, 10.0, ParamNotation.NEG_POW2),
                    ParamAxis("a", -40.0, -10.0, 0.5),
                    ParamAxis("b", 0.0, 40.0, 0.5),
                ),
                n_tuples=160,
                summary=(
                    "The root lies far out on a flat tail, just before the function falls to minus infinity on the "
                    "left. The further the interval reaches to the left, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, alpha: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ParabolicCylinderFunctionVParamConditions
        if not _LOWEST_ORDER <= alpha <= _HIGHEST_ORDER:
            return ParamTupleValidity.new_invalid(conditions.ALPHA_IS_IN_VERIFIED_RANGE)

        # ``alpha % 2`` lies above 1 only strictly between an odd integer and the next even one
        if not (alpha < 0.0 or alpha % 2.0 > 1.0):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_HAS_ROOT)
        elif not a < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_BELOW_B)
        elif not self._has_opposite_signs_at_bounds(alpha, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)

        abs_values_at_bounds = [abs(self.parametrized_fun(bound, 0.0, alpha, a, b)) for bound in (a, b)]
        if not (
            min(abs_values_at_bounds) >= LOWEST_ABS_FUNCTION_VALUE
            and max(abs_values_at_bounds) <= HIGHEST_ABS_FUNCTION_VALUE
        ):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # V(3/2, x) = sqrt(2/pi)*x*exp(x^2/4)
        FormulaTestCase.value(params={"alpha": 1.5, "a": -4.0, "b": 8.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"alpha": 1.5, "a": -4.0, "b": 8.0},
            x=2.0,
            c=0.0,
            expected=2.0 * math.sqrt(2.0 / math.pi) * math.exp(1.0),
            rtol=1e-15,
        ),
        FormulaTestCase.value(
            params={"alpha": 1.5, "a": -4.0, "b": 8.0},
            x=-3.0,
            c=1.0,
            expected=-4.0 * math.sqrt(2.0 / math.pi) * math.exp(4.0),
            rtol=1e-15,
        ),
        FormulaTestCase.invalid(params={"alpha": -40.5, "a": -8.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"alpha": 31.5, "a": -8.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"alpha": 2.0, "a": -8.0, "b": 8.0}),  # orders without a root
        FormulaTestCase.invalid(params={"alpha": 2.5, "a": -8.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"alpha": 1.5, "a": 8.0, "b": -4.0}),
        FormulaTestCase.invalid(params={"alpha": 1.5, "a": 1.0, "b": 8.0}),  # no root in the interval
        FormulaTestCase.invalid(params={"alpha": -1.0, "a": -40.0, "b": 8.0}),  # f is too small on the left tail
        FormulaTestCase.invalid(params={"alpha": 1.5, "a": -8.0, "b": 40.0}),  # f is too large at the upper bound
        FormulaTestCase.invalid(params={"alpha": 1.5, "a": -40.0, "b": 8.0}),  # f is too large at the lower bound
        FormulaTestCase.invalid(params={"alpha": 1.5, "a": -60.0, "b": 8.0}),  # V overflows on the left
        FormulaTestCase.interval_bounds(params={"alpha": 1.5, "a": -4.0, "b": 8.0}, expected=(-4.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ParabolicCylinderFunctionVPresentation(FormulaPresentation, formula=ParabolicCylinderFunctionV):
    """This class declares what a reader sees of `ParabolicCylinderFunctionV`."""

    param_presentations = (
        ParamPresentation(
            "alpha",
            latex_symbol=r"\alpha",
            meaning=(
                r"The order of $V$. Below 0, it sets the number of roots, which is $-\param{alpha}$ rounded up to an "
                "integer. The lower it is, the more waves the function has in the middle."
            ),
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = r"V(\param{alpha}, \x - \c)"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The parabolic cylinder function V of a real order. On the right, it grows faster than an exponential. On the "
        "left, it goes to plus or minus infinity just as fast, or falls to a flat tail at an integer order. For a "
        "negative order, it has waves in between."
    )
    notes = (
        r"$V(\param{alpha}, \x)$ is a solution of $y'' = \left(\frac{\x^2}{4} + \param{alpha}\right) y$ that is about "
        r"$\sqrt{\frac{2}{\pi}} \, \x^{\param{alpha} - 1/2} e^{\x^2 / 4}$ for a large $\x$. Other solutions grow in "
        r"the same way. $V$ is the one with $V(\param{alpha}, 0) = \frac{\pi \, 2^{\param{alpha}/2 + 1/4}}"
        r"{\Gamma\left(\frac{3}{4} - \frac{\param{alpha}}{2}\right)^2 "
        r"\Gamma\left(\frac{1}{4} + \frac{\param{alpha}}{2}\right)}$ and the slope "
        r"$\frac{\pi \, 2^{\param{alpha}/2 + 3/4}}{\Gamma\left(\frac{1}{4} - \frac{\param{alpha}}{2}\right)^2 "
        r"\Gamma\left(\frac{3}{4} + \frac{\param{alpha}}{2}\right)}$ at 0.",
        r"The literature writes the order $\param{alpha}$ as $a$, which is the lower bound of the interval here.",
        r"Just below $\param{alpha} = 0$, the function has 1 root on a flat tail on the left, and falls to minus "
        r"infinity left of it. The closer $\param{alpha}$ is to 0, the further left the root lies.",
        every_root_moves_by_c_note(),
        r"$\x - \c$ is computed exactly, as the sum of 2 floats, and $V$ with more correct digits than a float holds. "
        r"$f$ therefore has the right sign even at the floats next to a root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
