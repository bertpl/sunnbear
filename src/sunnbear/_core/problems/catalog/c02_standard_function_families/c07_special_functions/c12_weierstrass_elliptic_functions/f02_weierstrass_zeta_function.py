"""This formula is the Weierstrass zeta function, ``zeta(x - c)``, on an interval between 2 poles or across poles."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.interval_limits import MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO
from sunnbear._core.utils.math_functions import weierstrass_zeta

from .helpers import (
    HIGHEST_N_PERIODS,
    LATTICE_NOTE,
    Q1_MEANING,
    Q1_OF_SQUARE_LATTICE,
    WEIERSTRASS_ZETA_DEFINITIONS,
    argument_moved_off_poles,
    argument_moved_off_poles_note,
)


class WeierstrassZetaFunctionParamConditions(ParamConditionsEnum):
    """`WeierstrassZetaFunctionParamConditions` holds the conditions on the parameters of `WeierstrassZetaFunction`."""

    N1_AND_N2_ARE_INTEGERS_IN_RANGE = (
        r"$\param{n1}$ and $\param{n2}$ are integers of at least 0, and $\param{n1} + \param{n2} \le 2^{36}$, so that "
        r"$\x$ stays below $2^{50}$, up to which the formula can compute $\fn{\zeta}$"
    )
    Q1_IS_BETWEEN_0_AND_1 = r"$0 < \param{q1} < 1$, because the nome $1 - \param{q1}$ lies between 0 and 1"
    DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_PERIOD = r"$0 < \param{d1} < 2$ and $0 < \param{d2} < 2$"
    INTERVAL_IS_NOT_TOO_FAR_FROM_0 = (
        r"the upper bound is at most 100 times the width of the interval, as for every test problem of the benchmark "
        r"suites, because further from 0, rounding a bound would change the width too much. So for $\param{n1} = 0$, "
        r"$\param{n2}$ is at most 98"
    )
    FUNCTION_IS_POSITIVE_THEN_NEGATIVE_AT_BOUNDS = (
        r"$f$ is positive at the lower bound and negative at the upper bound, for $\c = 0$. In a period far from 0, a "
        r"root can lie extremely close to a pole, and $\param{d1}$ or $\param{d2}$ then has to be smaller than the "
        r"root's distance to that pole"
    )


class WeierstrassZetaFunction(Formula):
    """`WeierstrassZetaFunction` is ``zeta(x - c)`` on ``[2*n2 + d1, 2*(n1 + n2 + 1) - d2]``.

    The Weierstrass zeta function is an antiderivative of ``-p``, with ``p`` the Weierstrass elliptic function of the
    lattice that the module `helpers` describes. It has a simple pole at each even number, and between 2 poles it falls
    from infinity to minus infinity, through 1 root. ``zeta(x) - 1/x`` nears 0 as x nears 0.

    - ``n1`` is the number of poles in the interval, which holds ``n1 + 1`` roots.
    - ``n2`` is the number of periods between 0 and the pole left of the interval.
    - ``q1`` is the distance of the nome to 1, between 0 and 1.
    - ``d1`` is the distance from the pole left of the interval to the lower bound.
    - ``d2`` is the distance from the upper bound to the pole right of the interval.

    From one period of length 2 to the next, the function changes by ``2*zeta(1)``, which is negative for ``q1`` below
    about 0.81. So the further a period lies from 0, the closer its root lies to 1 of its 2 poles.

    A tuple is valid only when the function is positive at the lower bound and negative at the upper bound. In a period
    far from 0, ``d1`` or ``d2`` then has to be smaller than the distance from the root to its nearest pole.

    The interval ends at most 2^36 periods from 0, and its upper bound is at most
    `MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO` times its width.

    ``c`` shifts x, so every root and every pole moves by ``c``.

    `argument_moved_off_poles` keeps the argument at least 2^-60 from every pole, so that the function is finite at
    every x.

    References:
        - NIST Digital Library of Mathematical Functions, §23.2(ii), equations 23.2.5 and 23.2.7 for the definition,
          and §23.2(iii), equation 23.2.11, for the change per period. https://dlmf.nist.gov/23.2
    """

    number = (2, 7, 12, 2)
    name = "Weierstrass zeta function"
    stable_id = "qskvbglv"
    param_names = ("n1", "n2", "q1", "d1", "d2")
    param_conditions = (WeierstrassZetaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n1: float, n2: float, q1: float, d1: float, d2: float) -> float:
        """Evaluate ``zeta(x - c)``."""
        return weierstrass_zeta(argument_moved_off_poles(x - c), q1)

    def interval_bounds(self, n1: float, n2: float, q1: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[2*n2 + d1, 2*(n1 + n2 + 1) - d2]``."""
        return (2.0 * n2 + d1, 2.0 * (n1 + n2 + 1.0) - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the 1st period, a later period, and an interval across poles.

        - The 1st period: ``n1 = n2 = 0``.
        - A later period: ``n1 = 0``, with ``n2`` from 1 to 100.
        - Across poles: ``n1`` from 1 to 2^20, with ``n2`` from 0 to 100.

        In each recipe, ``q1`` goes from 0 to 1, and ``d1`` and ``d2`` from 2^-20 to 1/2. Both ends of ``q1`` are not
        valid. In the other invalid tuples, the root lies between a bound and the pole next to that bound, or the
        interval lies too far from 0 for its width.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n1", 0.0, 0.0, 1.0),
                    ParamAxis("n2", 0.0, 0.0, 1.0),
                    ParamAxis("q1", 0.0, 1.0, 0.01),
                    ParamAxis("d1", -20.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -20.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The interval lies between the pole at 0 and the next one, so the function falls from above 0 to "
                    "below it, steeply next to a bound that lies close to its pole."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n1", 0.0, 0.0, 1.0),
                    ParamAxis("n2", 1.0, 100.0, 1.0),
                    ParamAxis("q1", 0.0, 1.0, 0.01),
                    ParamAxis("d1", -20.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -20.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=140,
                summary=(
                    "The interval lies between 2 poles further from 0. The further out, the closer the root lies to 1 "
                    "of these poles, up to extremely close."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n1", 0.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("n2", 0.0, 100.0, 1.0),
                    ParamAxis("q1", 0.0, 1.0, 0.01),
                    ParamAxis("d1", -20.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -20.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=340,
                summary=(
                    "The interval holds from 1 to about 1 million poles, with 1 root between each 2 neighboring poles. "
                    "More poles are harder, up to some thousands, from where on the difficulty levels off."
                ),
            ),
        )

    def check_param_tuple_validity(self, n1: float, n2: float, q1: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WeierstrassZetaFunctionParamConditions
        if not (min(n1, n2) >= 0.0 and n1 + n2 <= HIGHEST_N_PERIODS and n1 == math.floor(n1) and n2 == math.floor(n2)):
            return ParamTupleValidity.new_invalid(conditions.N1_AND_N2_ARE_INTEGERS_IN_RANGE)
        elif not 0.0 < q1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.Q1_IS_BETWEEN_0_AND_1)
        elif not (0.0 < d1 < 2.0 and 0.0 < d2 < 2.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_PERIOD)

        params = (n1, n2, q1, d1, d2)
        a, b = self.interval_bounds(*params)
        # a is positive, so b is the bound further from 0
        if not b <= MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO * (b - a):
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_IS_NOT_TOO_FAR_FROM_0)
        elif not self.parametrized_fun(a, 0.0, *params) > 0.0 > self.parametrized_fun(b, 0.0, *params):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_POSITIVE_THEN_NEGATIVE_AT_BOUNDS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # zeta(1) = pi/4 for a square lattice
        FormulaTestCase.value(
            params={"n1": 0.0, "n2": 0.0, "q1": Q1_OF_SQUARE_LATTICE, "d1": 0.25, "d2": 0.25},
            x=1.0,
            c=0.0,
            expected=0.25 * math.pi,
            rtol=1e-14,
        ),
        # zeta(3) = zeta(1) + 2*zeta(1), and c = 1/4 shifts x
        FormulaTestCase.value(
            params={"n1": 1.0, "n2": 0.0, "q1": Q1_OF_SQUARE_LATTICE, "d1": 0.25, "d2": 0.25},
            x=3.25,
            c=0.25,
            expected=0.75 * math.pi,
            rtol=1e-14,
        ),
        # at the pole at 2, the function is evaluated 2^-60 right of the pole, where it is close to 1/2^-60
        FormulaTestCase.value(
            params={"n1": 1.0, "n2": 0.0, "q1": 0.5, "d1": 0.25, "d2": 0.25}, x=2.0, c=0.0, expected=2.0**60, rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"n1": 0.0, "n2": 0.0, "q1": 0.5, "d1": 0.25, "d2": 0.25},
            x=0.25,
            c=0.25,
            expected=2.0**60,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"n1": -1.0, "n2": 1.0, "q1": 0.5, "d1": 0.25, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n1": 0.5, "n2": 0.0, "q1": 0.5, "d1": 0.25, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.5, "q1": 0.5, "d1": 0.25, "d2": 0.25}),
        # the function has opposite signs at the bounds, but the upper bound lies too far from 0
        FormulaTestCase.invalid(params={"n1": 2.0**36, "n2": 1.0, "q1": 0.8069, "d1": 2.0**-13, "d2": 2.0**-13}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.0, "d1": 0.25, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 1.0, "d1": 0.25, "d2": 0.25}),
        # the upper bound is just below 200, and the interval's width just below 2
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 99.0, "q1": 0.8, "d1": 2.0**-20, "d2": 2.0**-20}),
        # a bound at a pole, and past a pole
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.5, "d1": 0.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.5, "d1": 0.25, "d2": 0.0}),
        FormulaTestCase.invalid(params={"n1": 1.0, "n2": 0.0, "q1": 0.5, "d1": 2.25, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n1": 1.0, "n2": 0.0, "q1": 0.5, "d1": 0.25, "d2": 2.25}),
        # a positive value at both bounds, and a negative value at both bounds
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.95, "d1": 0.25, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.5, "d1": 1.0, "d2": 0.25}),
        # a negative value at the lower bound and a positive one at the upper bound: the interval holds no root
        FormulaTestCase.invalid(params={"n1": 1.0, "n2": 0.0, "q1": 0.8069, "d1": 1.75, "d2": 1.75}),
        FormulaTestCase.interval_bounds(
            params={"n1": 3.0, "n2": 2.0, "q1": 0.5, "d1": 0.25, "d2": 0.125}, expected=(4.25, 11.875)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class WeierstrassZetaFunctionPresentation(FormulaPresentation, formula=WeierstrassZetaFunction):
    """This class declares what a reader sees of `WeierstrassZetaFunction`."""

    param_presentations = (
        ParamPresentation(
            "n1",
            latex_symbol="n_1",
            meaning=r"The number of poles in the interval, which holds $\param{n1} + 1$ roots.",
        ),
        ParamPresentation(
            "n2",
            latex_symbol="n_2",
            meaning="The number of periods between 0 and the pole left of the interval. Each period lies a step higher "
            "or lower than the one before, so in a later period the root lies closer to a pole.",
        ),
        ParamPresentation("q1", latex_symbol="q_1", meaning=Q1_MEANING),
        ParamPresentation(
            "d1", latex_symbol="d_1", meaning="The distance from the pole left of the interval to the lower bound."
        ),
        ParamPresentation(
            "d2", latex_symbol="d_2", meaning="The distance from the upper bound to the pole right of the interval."
        ),
    )
    definitions = WEIERSTRASS_ZETA_DEFINITIONS
    expression = r"\fn{\zeta}(\x - \c)"
    interval = r"[2 \param{n2} + \param{d1}, 2 (\param{n1} + \param{n2} + 1) - \param{d2}]"
    summary = (
        r"The Weierstrass zeta function, an antiderivative of $-\fn{\wp}$, with $\fn{\wp}$ the Weierstrass elliptic "
        "function. It has a simple pole in every period and falls through 1 root between 2 neighboring poles, but each "
        "period lies a step higher or lower than the one before."
    )
    notes = (
        LATTICE_NOTE,
        r"$\fn{\zeta}(\x) - \frac{1}{\x}$ nears 0 as $\x$ nears 0, which fixes the constant of integration between the "
        r"poles at 0 and 2. $\fn{\zeta}(\x + 2) = \fn{\zeta}(\x) + 2 \fn{\zeta}(1)$ gives the function in every other "
        r"period.",
        r"$f$ also changes sign at every pole, where it has no root.",
        every_root_moves_by_c_note(),
        argument_moved_off_poles_note(r"\x - \c"),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
