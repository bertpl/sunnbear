"""This formula is the digamma function, on an interval that lies between 2 poles, across poles, or right of them."""

import math

from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, every_root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.double_double import DoubleDouble, dd_sub
from sunnbear._core.utils.interval_bound_to_width_ratio import exceeds_max_valid_interval_bound_to_width_ratio
from sunnbear._core.utils.math_functions import dd_digamma

from .extremum_locations_and_pole_offset import POLE_OFFSET

# `_HIGHEST_N1_PLUS_N2` limits the interval to the range ``x > -100``, on which the tests verify `dd_digamma`.
_HIGHEST_N1_PLUS_N2 = 99
# For a lower bound closer to the pole left of it than this, the range of c is too narrow.
_LOWEST_D1 = 2.0**-20


class DigammaFunctionParamConditions(ParamConditionsEnum):
    """`DigammaFunctionParamConditions` holds the conditions on the parameters of `DigammaFunction`."""

    N1_AND_N2_ARE_INTEGERS_IN_RANGE = (
        r"$\param{n1}$ and $\param{n2}$ are integers of at least 0, and $\param{n1} + \param{n2} < 100$, because the "
        r"computation of $\psi$ is verified only right of $\x = -100$"
    )
    D1_IS_IN_RANGE = r"$\param{d1} > 0$, and $\param{d1} < 1$ if a pole lies in or right of the interval"
    LOWER_BOUND_IS_AWAY_FROM_POLE = (
        rf"$\param{{d1}} \ge 2^{{-20}}$, so that the lower bound lies away from the pole left of it, "
        rf"{c_range_too_narrow_reason()}"
    )
    D2_IS_IN_RANGE = r"$\param{d2} > 0$, and $\param{d2} < 1$ if a pole lies right of the interval"
    INTERVAL_IS_NOT_TOO_FAR_FROM_0 = (
        r"no bound lies further from 0 than 100 times the width of the interval, as for every test problem of the "
        r"benchmark suites, because further from 0, rounding a bound would change the width too much"
    )
    FUNCTION_IS_NEGATIVE_THEN_POSITIVE_AT_BOUNDS = (
        r"$f$ is negative at the lower bound and positive at the upper bound, for $\c = 0$. The further left the "
        r"interval starts, the closer its 1st root lies to the pole left of it, and the smaller $\param{d1}$ has to be"
    )


class DigammaFunction(Formula):
    """`DigammaFunction` is ``psi(x - c)`` on ``[-n1 - n2 + d1, -n2 + d2]``, with ``psi = Gamma'/Gamma``.

    The digamma function ``psi`` has a pole at 0 and at each negative integer. Between 2 neighboring poles, it rises
    from minus infinity to infinity, through 1 root. Right of 0, it rises from minus infinity through its positive root,
    1.4616, and then grows as slowly as a logarithm.

    - ``n1`` is the number of poles in the interval.
    - ``n2`` is the number of poles right of the interval.
    - ``d1`` is the distance from the lower bound to the pole left of it.
    - ``d2`` is the distance from the upper bound to the pole left of it.

    A tuple is valid only when the function is negative at the lower bound and positive at the upper bound, so the
    interval holds ``n1 + 1`` roots.

    There are at most `_HIGHEST_N1_PLUS_N2` poles in and right of the interval. ``d1`` is at least `_LOWEST_D1`, and no
    bound lies further from 0 than `MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO` times the interval's width.

    ``c`` shifts x. The function goes from infinity to minus infinity at a pole, so a shift that moves a pole across a
    bound changes the sign at that bound.

    The poles lie `POLE_OFFSET` right of the integers, so that the function is finite at every x: the formula evaluates
    ``psi`` at the double-double ``x - c - POLE_OFFSET``.

    The formula rounds ``x - c`` to a float64 first: no float64 lies on a moved pole, but the exact difference ``x - c``
    could lie on one.

    References:
        - NIST Digital Library of Mathematical Functions, §5.2(i), for the definition, and §5.4(iii), for the zeros.
          https://dlmf.nist.gov/5.2
    """

    number = (2, 7, 2, 3)
    name = "Digamma function"
    stable_id = "khw8v2jd"
    param_names = ("n1", "n2", "d1", "d2")
    param_conditions = (DigammaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n1: float, n2: float, d1: float, d2: float) -> float:
        """Evaluate ``psi(x - c - POLE_OFFSET)``."""
        return dd_digamma(dd_sub(DoubleDouble(x - c, 0.0), POLE_OFFSET)).hi

    def interval_bounds(self, n1: float, n2: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-n1 - n2 + d1, -n2 + d2]``."""
        return (-n1 - n2 + d1, -n2 + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the positive root, an interval between 2 poles, and an interval across poles.

        - The positive root: ``n1 = n2 = 0``, with ``d1`` from 2^-20 to 1 and ``d2`` from 2 to 2^40.
        - Between 2 poles: ``n1 = 0``, with ``n2`` from 1 to 100, ``d1`` from 2^-20 to 1/4 and ``d2`` from 0.5 to 1.

          The tuples with ``d2 = 1`` are invalid, and so are those whose interval lies too far from 0 for its width. The
          recipe is small, because ``n2``, ``d1`` and ``d2`` hardly change the difficulty.
        - Across poles: ``n2 = 0``, with ``n1`` at the powers of 2 from 1 to 64, ``d1`` from 2^-20 to 1/4 and ``d2``
          from 2 to 2^40.

        Across poles, ``d1`` goes no higher than 1/4, because the 1st root lies closer to the pole left of it as ``n1``
        grows. At ``d1 = 1/4`` and ``n1 = 64``, the lower bound already lies right of that root, where the function is
        positive, so `check_param_tuple_validity` drops those tuples.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n1", 0.0, 0.0, 1.0),
                    ParamAxis("n2", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 1.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The root is the positive one. The interval starts close to the pole at 0, in some test problems "
                    "extremely close, and ends where the function grows slowly. Wider intervals are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n1", 0.0, 0.0, 1.0),
                    ParamAxis("n2", 1.0, 100.0, 1.0),
                    ParamAxis("d1", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 0.5, 1.0, 0.05),
                ),
                n_tuples=120,
                summary=(
                    "The interval lies between 2 neighboring poles, and starts close to the left one, in some test "
                    "problems extremely close. The function rises from minus infinity at the left pole to infinity at "
                    "the right one."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n1", 0.0, 6.0, 1.0, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("n2", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 1.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=160,
                summary=(
                    "The interval holds 1 or more poles, and ends where the function grows slowly. At a pole, the "
                    "function jumps from far above 0 to far below it, so a solver can also end there."
                ),
            ),
        )

    def check_param_tuple_validity(self, n1: float, n2: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DigammaFunctionParamConditions
        if not (
            min(n1, n2) >= 0.0 and n1 + n2 <= _HIGHEST_N1_PLUS_N2 and n1 == math.floor(n1) and n2 == math.floor(n2)
        ):
            return ParamTupleValidity.new_invalid(conditions.N1_AND_N2_ARE_INTEGERS_IN_RANGE)
        elif not (d1 > 0.0 and (n1 + n2 == 0.0 or d1 < 1.0)):
            return ParamTupleValidity.new_invalid(conditions.D1_IS_IN_RANGE)
        elif not d1 >= _LOWEST_D1:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_IS_AWAY_FROM_POLE)
        elif not (d2 > 0.0 and (n2 == 0.0 or d2 < 1.0)):
            return ParamTupleValidity.new_invalid(conditions.D2_IS_IN_RANGE)

        params = (n1, n2, d1, d2)
        a, b = self.interval_bounds(*params)
        if exceeds_max_valid_interval_bound_to_width_ratio(a, b):
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_IS_NOT_TOO_FAR_FROM_0)
        elif not self.parametrized_fun(a, 0.0, *params) < 0.0 < self.parametrized_fun(b, 0.0, *params):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NEGATIVE_THEN_POSITIVE_AT_BOUNDS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # psi(1) is minus Euler's constant
        FormulaTestCase.value(
            params={"n1": 0.0, "n2": 0.0, "d1": 0.5, "d2": 2.0}, x=1.0, c=0.0, expected=-0.5772156649015329, rtol=1e-15
        ),
        # psi(2) = 1 + psi(1)
        FormulaTestCase.value(
            params={"n1": 0.0, "n2": 0.0, "d1": 0.5, "d2": 2.0},
            x=2.25,
            c=0.25,
            expected=0.42278433509846713,
            rtol=1e-15,
        ),
        # psi(-1/2) = 2 + psi(1) - 2*log(2)
        FormulaTestCase.value(
            params={"n1": 0.0, "n2": 1.0, "d1": 0.25, "d2": 0.75},
            x=-0.5,
            c=0.0,
            expected=2.0 - 0.5772156649015329 - 2.0 * math.log(2.0),
            rtol=1e-14,
        ),
        # the poles at -1 and 0 lie right of x, at a distance of 2^-60 + 2^-120
        FormulaTestCase.value(
            params={"n1": 2.0, "n2": 0.0, "d1": 0.25, "d2": 2.0}, x=-1.0, c=0.0, expected=2.0**60, rtol=1e-15
        ),
        FormulaTestCase.value(
            params={"n1": 2.0, "n2": 0.0, "d1": 0.25, "d2": 2.0}, x=0.0, c=0.0, expected=2.0**60, rtol=1e-15
        ),
        # at x = 2^-60, the pole at 2^-60 + 2^-120 lies 2^-120 right of x
        FormulaTestCase.value(
            params={"n1": 1.0, "n2": 0.0, "d1": 0.25, "d2": 2.0}, x=2.0**-60, c=0.0, expected=2.0**120, rtol=1e-15
        ),
        FormulaTestCase.invalid(params={"n1": -1.0, "n2": 1.0, "d1": 0.25, "d2": 0.75}),
        FormulaTestCase.invalid(params={"n1": 0.5, "n2": 0.0, "d1": 0.25, "d2": 2.0}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.5, "d1": 0.25, "d2": 0.75}),
        FormulaTestCase.invalid(params={"n1": 50.0, "n2": 50.0, "d1": 0.25, "d2": 0.75}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "d1": 0.0, "d2": 2.0}),  # the lower bound on a pole
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "d1": 2.0**-21, "d2": 2.0}),  # too close to the pole
        FormulaTestCase.invalid(params={"n1": 1.0, "n2": 0.0, "d1": 0.25, "d2": 0.0}),  # the upper bound on a pole
        FormulaTestCase.invalid(params={"n1": 1.0, "n2": 0.0, "d1": 1.25, "d2": 2.0}),  # the lower bound past a pole
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 1.0, "d1": 0.25, "d2": 1.25}),  # the upper bound past a pole
        # the lower bound is just above -99, and the interval's width is 0.95
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 99.0, "d1": 2.0**-20, "d2": 0.95}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "d1": 1.75, "d2": 2.0}),  # f is positive at both bounds
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "d1": 0.5, "d2": 1.0}),  # f is negative at both bounds
        # f is positive at the lower bound and negative at the upper one, so the interval holds only 1 root
        FormulaTestCase.invalid(params={"n1": 2.0, "n2": 0.0, "d1": 0.75, "d2": 1.0}),
        FormulaTestCase.interval_bounds(params={"n1": 3.0, "n2": 2.0, "d1": 0.25, "d2": 0.75}, expected=(-4.75, -1.25)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DigammaFunctionPresentation(FormulaPresentation, formula=DigammaFunction):
    """This class declares what a reader sees of `DigammaFunction`."""

    param_presentations = (
        ParamPresentation(
            "n1",
            latex_symbol="n_1",
            meaning=r"The number of poles in the interval, which holds $\param{n1} + 1$ roots.",
        ),
        ParamPresentation(
            "n2",
            latex_symbol="n_2",
            meaning=(
                r"The number of poles right of the interval. If $\param{n2} = 0$, the last root is the positive one, "
                r"near $\x = 1.46$."
            ),
        ),
        ParamPresentation(
            "d1", latex_symbol="d_1", meaning="The distance from the lower bound to the pole left of it."
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning="The distance from the upper bound to the pole left of it."
        ),
    )
    definitions = ((r"\tmp{\delta}", r"2^{-60} + 2^{-120}"),)
    expression = r"\psi(\x - \c - \tmp{\delta})"
    interval = r"[-\param{n1} - \param{n2} + \param{d1}, -\param{n2} + \param{d2}]"
    summary = (
        "The digamma function, the derivative of the logarithm of the gamma function. It rises through 1 root between "
        "every 2 neighboring poles. Right of its last pole, it rises through its last root, and then grows as slowly "
        "as a logarithm."
    )
    notes = (
        r"$\psi(\x) = \frac{\Gamma'(\x)}{\Gamma(\x)}$ has a pole at 0 and at every negative integer. $f$ also changes "
        r"sign at every pole, where it has no root.",
        r"$\tmp{\delta}$ moves the poles of $f$, so that no float lies on a pole and $f$ is finite at every $\x$. "
        r"$\tmp{\delta}$ has 2 terms, because $2^{-60}$ alone would move the pole at 0 to a float.",
        every_root_moves_by_c_note(),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
