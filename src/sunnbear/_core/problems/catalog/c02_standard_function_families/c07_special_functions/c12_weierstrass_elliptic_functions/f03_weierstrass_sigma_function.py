"""This formula is the Weierstrass sigma function, ``sigma(x - c)``, on an interval with 1 or more of its zeros."""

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
from sunnbear._core.utils.math_functions import (
    HIGHEST_N_DECADES_OF_FUNCTION_VALUES,
    weierstrass_sigma,
    weierstrass_zeta,
)

from .helpers import (
    HIGHEST_N_PERIODS,
    LATTICE_NOTE,
    Q1_MEANING,
    Q1_OF_SQUARE_LATTICE,
    WEIERSTRASS_ZETA_DEFINITIONS,
)

# This is sigma(1) for `Q1_OF_SQUARE_LATTICE`.
_VALUE_AT_1_OF_SQUARE_LATTICE = 2.0**2.25 * math.sqrt(math.pi) * math.exp(0.125 * math.pi) / math.gamma(0.25) ** 2


class WeierstrassSigmaFunctionParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `WeierstrassSigmaFunction`."""

    N1_AND_N2_ARE_INTEGERS_IN_RANGE = (
        r"$\param{n1}$ and $\param{n2}$ are integers of at least 0, and $2 \param{n1} + \param{n2} \le 2^{36}$, so "
        r"that $\x$ stays below $2^{50}$, up to which the formula can compute $\fn{\sigma}$"
    )
    Q1_IS_BETWEEN_0_AND_1 = r"$0 < \param{q1} < 1$, because the nome $1 - \param{q1}$ lies between 0 and 1"
    DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING = (
        r"$0 < \param{d1} < 2$ and $0 < \param{d2} < 2$, so that no root lies on a bound, and no further root "
        r"lies in the interval"
    )
    FUNCTION_VALUE_RATIOS_ARE_IN_FLOAT_RANGE = (
        r"$\frac{|\fn{\zeta}(1)|}{2} \x^2 \le 300$ at both bounds, so that the factor $e^{\fn{\zeta}(1) \x^2 / 2}$ "
        r"stays between $e^{-300}$ and $e^{300}$ and solvers can divide 2 function values. This excludes a "
        r"$\param{q1}$ close to 0, and the further the interval reaches from 0, the closer $\param{q1}$ has to lie to "
        r"0.81, where $\fn{\zeta}(1)$ is 0"
    )


class WeierstrassSigmaFunction(Formula):
    """`WeierstrassSigmaFunction` is ``sigma(x - c)`` on ``[2*n2 - d1, 2*(n2 + 2*n1) + d2]``.

    The logarithmic derivative ``sigma'/sigma`` of the Weierstrass sigma function is the Weierstrass zeta function of
    the lattice that the module `helpers` describes, and ``sigma(x)/x`` nears 1 as x nears 0.

    ``sigma`` has no poles, and its zeros on the real axis are the even numbers. Between them lie waves, alternately up
    and down, whose height follows the factor ``exp(zeta(1)*x^2/2)``: ``sigma`` equals this factor times a function that
    repeats from one period of length 2 to the next with the opposite sign.

    - ``n1`` is half the number of roots in the interval besides the first one, so the interval holds ``2*n1 + 1``
      roots.
    - ``n2`` is the number of the roots 0, 2, 4, ... that lie left of the interval's first root, ``2*n2``. Further from
      0, neighboring waves differ more in height.
    - ``q1`` is the distance of the nome to 1, between 0 and 1. The waves grow with the distance from 0 for a ``q1``
      above about 0.81, where ``zeta(1)`` is positive, and shrink below it.
    - ``d1`` is the distance from the first root to the lower bound, and ``d2`` is the distance from the last root to
      the upper bound. Both are below 2, so that no further root lies in the interval.

    A tuple is valid only when the exponent ``zeta(1)*x^2/2`` stays between -300 and 300 on the interval, so that a
    solver can divide 2 function values without overflow, and the interval ends at most 2^36 periods from 0.

    ``c`` shifts x, so every root moves by ``c``. The formula passes ``x - c`` to `weierstrass_sigma` without rounding
    it, so that the function keeps its relative accuracy next to every root.

    References:
        - NIST Digital Library of Mathematical Functions, §23.2(ii), equations 23.2.6 and 23.2.8 for the definition,
          and §23.2(iii), equation 23.2.15, for the change per period. https://dlmf.nist.gov/23.2
    """

    number = (2, 7, 12, 3)
    name = "Weierstrass sigma function"
    stable_id = "xuwaucwp"
    param_names = ("n1", "n2", "q1", "d1", "d2")
    param_conditions = (WeierstrassSigmaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n1: float, n2: float, q1: float, d1: float, d2: float) -> float:
        """Evaluate ``sigma(x - c)``."""
        return weierstrass_sigma(two_sum(x, -c), q1)

    def interval_bounds(self, n1: float, n2: float, q1: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[2*n2 - d1, 2*(n2 + 2*n1) + d2]``."""
        return (2.0 * n2 - d1, 2.0 * (n2 + 2.0 * n1) + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: the root at 0 between wide or narrow waves, 1 root further out, and several roots.

        - The root at 0, wide waves: ``n1 = n2 = 0``, with ``q1`` from 0.35 to 1.
        - The root at 0, narrow waves: ``n1 = n2 = 0``, with ``q1`` up to 0.3. The sweep over ``q1`` starts at 0, which
          is not valid.
        - A root further out: ``n1 = 0``, with ``n2`` from 1 to 20 and ``q1`` from 0.4 to 1.
        - Several roots: ``n1`` from 1 to 20, with ``n2`` from 0 to 20 and ``q1`` from 0.5 to 1.

        In each recipe, ``d1`` and ``d2`` go from 0 to 2. Both ends are not valid, nor is the end 1 of ``q1``.

        In every recipe except the one with wide waves around the root at 0, many other tuples are not valid either,
        because the height of the waves spans too many orders of magnitude.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n1", 0.0, 0.0, 1.0),
                    ParamAxis("n2", 0.0, 0.0, 1.0),
                    ParamAxis("q1", 0.35, 1.0, 0.05),
                    ParamAxis("d1", 0.0, 2.0, 0.25),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=50,
                summary=(
                    "The interval holds only the root at 0, and the function is close to a sine for a nome of about "
                    "0.2. Most of these test problems are easy."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n1", 0.0, 0.0, 1.0),
                    ParamAxis("n2", 0.0, 0.0, 1.0),
                    ParamAxis("q1", 0.0, 0.3, 0.01),
                    ParamAxis("d1", 0.0, 2.0, 0.25),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=310,
                summary=(
                    "The interval holds only the root at 0, between 2 narrow waves that fall off fast on their outer "
                    "sides."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n1", 0.0, 0.0, 1.0),
                    ParamAxis("n2", 1.0, 20.0, 1.0),
                    ParamAxis("q1", 0.4, 1.0, 0.05),
                    ParamAxis("d1", 0.0, 2.0, 0.25),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=300,
                summary=(
                    "The interval holds 1 root further from 0, where the waves on its 2 sides differ in height, by up "
                    "to many orders of magnitude."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n1", 1.0, 20.0, 1.0),
                    ParamAxis("n2", 0.0, 20.0, 1.0),
                    ParamAxis("q1", 0.5, 1.0, 0.05),
                    ParamAxis("d1", 0.0, 2.0, 0.25),
                    ParamAxis("d2", 0.0, 2.0, 0.25),
                ),
                n_tuples=950,
                summary=(
                    "The interval holds several roots, and the waves between them grow or shrink with the distance "
                    "from 0, up to extremely fast."
                ),
            ),
        )

    def check_param_tuple_validity(self, n1: float, n2: float, q1: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WeierstrassSigmaFunctionParamConditions
        if not (
            min(n1, n2) >= 0.0 and 2.0 * n1 + n2 <= HIGHEST_N_PERIODS and n1 == math.floor(n1) and n2 == math.floor(n2)
        ):
            return ParamTupleValidity.new_invalid(conditions.N1_AND_N2_ARE_INTEGERS_IN_RANGE)
        elif not 0.0 < q1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.Q1_IS_BETWEEN_0_AND_1)
        elif not (0.0 < d1 < 2.0 and 0.0 < d2 < 2.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING)

        # The limit of the exponent comes from `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`, as for f's factor ``exp(g)`` with
        # ``g = zeta(1)*x^2/2``. The exponent is largest in magnitude at the bound further from 0.
        a, b = self.interval_bounds(n1, n2, q1, d1, d2)
        half_of_zeta_at_1 = 0.5 * weierstrass_zeta(DoubleDouble(1.0, 0.0), q1)
        if not abs(half_of_zeta_at_1) * max(a * a, b * b) <= HIGHEST_N_DECADES_OF_FUNCTION_VALUES:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUE_RATIOS_ARE_IN_FLOAT_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(
            params={"n1": 0.0, "n2": 0.0, "q1": 0.5, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=0.0
        ),
        FormulaTestCase.value(
            params={"n1": 1.0, "n2": 0.0, "q1": 0.5, "d1": 1.0, "d2": 1.0}, x=2.25, c=0.25, expected=0.0
        ),
        # sigma is odd, and has a closed-form value at 1 for a square lattice
        FormulaTestCase.value(
            params={"n1": 0.0, "n2": 0.0, "q1": Q1_OF_SQUARE_LATTICE, "d1": 1.0, "d2": 1.0},
            x=-1.0,
            c=0.0,
            expected=-_VALUE_AT_1_OF_SQUARE_LATTICE,
            rtol=1e-14,
        ),
        # sigma(3) = -exp(4*zeta(1))*sigma(1), and zeta(1) = pi/4 for a square lattice; c = 1/2 shifts x
        FormulaTestCase.value(
            params={"n1": 1.0, "n2": 0.0, "q1": Q1_OF_SQUARE_LATTICE, "d1": 1.0, "d2": 1.0},
            x=3.5,
            c=0.5,
            expected=-math.exp(math.pi) * _VALUE_AT_1_OF_SQUARE_LATTICE,
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"n1": -1.0, "n2": 2.0, "q1": 0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n1": 0.5, "n2": 0.0, "q1": 0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.5, "q1": 0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 2.0**37, "q1": 0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 1.0, "d1": 1.0, "d2": 1.0}),
        # a root on a bound, and a further root on a bound
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.5, "d1": 0.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.5, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.5, "d1": 2.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.5, "d1": 1.0, "d2": 2.0}),
        # the exponent is too large in magnitude: at the upper bound for a shrinking and for a growing factor, and at
        # the lower bound
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 4.0, "q1": 0.5, "d1": 1.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 14.0, "q1": 0.99, "d1": 1.0, "d2": 0.25}),
        FormulaTestCase.invalid(params={"n1": 0.0, "n2": 0.0, "q1": 0.05, "d1": 1.0, "d2": 0.25}),
        FormulaTestCase.interval_bounds(
            params={"n1": 1.0, "n2": 1.0, "q1": 0.5, "d1": 0.5, "d2": 0.25}, expected=(1.5, 6.25)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class WeierstrassSigmaFunctionPresentation(FormulaPresentation, formula=WeierstrassSigmaFunction):
    """This class declares what a reader sees of `WeierstrassSigmaFunction`."""

    param_presentations = (
        ParamPresentation(
            "n1",
            latex_symbol="n_1",
            meaning=r"Half the number of further roots in the interval, which holds $2 \param{n1} + 1$ roots.",
        ),
        ParamPresentation(
            "n2",
            latex_symbol="n_2",
            meaning="The number of roots between 0 and the interval, 0 included. Further from 0, the waves differ more "
            "in height.",
        ),
        ParamPresentation(
            "q1",
            latex_symbol="q_1",
            meaning=Q1_MEANING
            + " Above about 0.81, the waves grow with the distance from 0, and below it they shrink.",
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the first root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the last root to the upper bound."),
    )
    definitions = (
        *WEIERSTRASS_ZETA_DEFINITIONS,
        (r"\frac{\fn{\sigma}'(\x)}{\fn{\sigma}(\x)}", r"\fn{\zeta}(\x)"),
    )
    expression = r"\fn{\sigma}(\x - \c)"
    interval = r"[2 \param{n2} - \param{d1}, 2 (\param{n2} + 2 \param{n1}) + \param{d2}]"
    summary = (
        r"The Weierstrass sigma function, whose logarithmic derivative is the Weierstrass zeta function $\fn{\zeta}$. "
        "It has no poles, and its roots lie at equal distances. Between them lie waves, alternately up and down, which "
        "shrink with the distance from 0 like a bell curve, or grow like its reciprocal."
    )
    notes = (
        LATTICE_NOTE,
        r"The roots are the even numbers, for $\c = 0$.",
        r"$\fn{\zeta}(\x) - \frac{1}{\x}$ nears 0 and $\frac{\fn{\sigma}(\x)}{\x}$ nears 1 as $\x$ nears 0, which "
        r"fixes both constants of integration.",
        r"The height of the waves follows the factor $e^{\fn{\zeta}(1) \x^2 / 2}$, because $\fn{\sigma}$ is this "
        r"factor times a function that repeats from one period to the next with the opposite sign. $\fn{\zeta}(1)$ is "
        r"positive for a $\param{q1}$ above about 0.81, and negative below it.",
        every_root_moves_by_c_note(),
        r"The formula computes $\x - \c$ without rounding it, so that $f$ keeps full precision next to every root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
