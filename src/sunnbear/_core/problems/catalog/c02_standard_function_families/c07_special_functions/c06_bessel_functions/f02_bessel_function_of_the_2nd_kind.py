"""This formula is the Bessel function of the 2nd kind, ``Y_nu(x*exp(-c/n))``, on an interval next to its pole at 0."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES, bessel_yv, bessel_yv_zero

# `_HIGHEST_ORDER` is the largest order for which `bessel_yv` is verified; above it, `bessel_yv` returns NaN.
_HIGHEST_ORDER = 20.0
# `_HIGHEST_N_CRESTS` keeps x below 1e12, up to which `bessel_yv` is verified.
_HIGHEST_N_CRESTS = 2.0**36
# `_HIGHEST_ABS_FUNCTION_VALUE` is the square root of ``10^HIGHEST_N_DECADES_OF_FUNCTION_VALUES``, because some solvers
# square the function's values.
_HIGHEST_ABS_FUNCTION_VALUE = 10.0 ** (0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)


class BesselFunctionOfTheSecondKind(Formula):
    """`BesselFunctionOfTheSecondKind` is ``Y_nu(x*exp(-c/n))`` on ``[a, b]``, with ``b`` next to the top of a crest.

    ``Y_nu`` is the Bessel function of the 2nd kind of the real order ``nu``. It rises from minus infinity at its pole
    at 0, through its 1st zero, to its 1st crest.

    From the 1st crest on, ``Y_nu`` oscillates, with an amplitude that shrinks as ``sqrt(2/(pi*x))`` and zeros whose
    spacing tends to ``pi``. The higher the order, the further from 0 the waves start.

    - ``nu`` is the order, from 0 to 20. The higher it is, the steeper the pole.
    - ``n`` is the number of crests in the interval, an integer of at least 1. The upper bound ``b`` lies halfway
      between the zeros on both sides of the ``n``-th crest, so the interval holds ``2*n - 1`` zeros.
    - ``a`` is the lower bound of the interval, and so its distance from the pole.

    ``b`` follows from ``n``, because the function is negative at ``a``: at a round value of ``b`` it would often be
    negative too, and so have the same sign at both bounds.

    `BesselFunctionOfTheFirstKind` has other parameters: it places 1 zero, or a crossing of a level, in each interval.

    ``c`` scales x, so that the pole at 0 never moves into the interval. With the exponent ``-c/n``, ``c`` changes the
    phase of the last waves by about the same amount at every ``n``.

    References:
        - NIST Digital Library of Mathematical Functions, §10.2 for the definition, and §10.21 for the zeros.
          https://dlmf.nist.gov/10.2
    """

    number = (2, 7, 6, 2)
    name = "Bessel function of the 2nd kind"
    stable_id = "i34fr5uc"
    param_names = ("nu", "n", "a")

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, n: float, a: float) -> float:
        """Evaluate ``Y_nu(x*exp(-c/n))``."""
        return bessel_yv(nu, x * math.exp(-c / n))

    def interval_bounds(self, nu: float, n: float, a: float) -> tuple[float, float]:
        """Return ``[a, b]``, with ``b`` halfway between zero number ``2*n - 1`` and zero number ``2*n`` of ``Y_nu``."""
        return (a, 0.5 * (bessel_yv_zero(nu, 2.0 * n - 1.0) + bessel_yv_zero(nu, 2.0 * n)))

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 for intervals with the 1st zero, and 1 for intervals with many zeros.

        - The 1st zero: ``n = 1``, with ``nu`` from 0 to 20 and ``a`` from 2^-20 to 1/2.
        - Many zeros: ``n`` from 2 to 2^30, with ``nu`` from 0 to 20 and ``a`` from 2^-10 to 1/2. The difficulty rises
          up to about 2^30 crests, and hardly beyond.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", 0.0, 20.0, 0.5),
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("a", -20.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The interval starts close to the pole, in some test problems extremely close, and holds 1 root. "
                    "The higher the order, the steeper the pole, and the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", 0.0, 20.0, 2.5),
                    ParamAxis("n", 1.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("a", -10.0, -1.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=190,
                summary=(
                    "The interval starts next to the pole and holds from a few to an extremely large number of roots, "
                    "on waves that slowly get lower. More roots and a higher order make the test problems harder."
                ),
            ),
        )

    def is_param_tuple_valid(self, nu: float, n: float, a: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        is_order_valid = 0.0 <= nu <= _HIGHEST_ORDER
        is_n_valid = 1.0 <= n <= _HIGHEST_N_CRESTS and n == math.floor(n)
        if not (is_order_valid and is_n_valid and 0.0 < a < bessel_yv_zero(nu, 1.0)):
            return False
        else:
            # the c-range ends where the last zero in the interval reaches the upper bound, so the factor on x is at
            # least `lowest_scale`
            _, b = self.interval_bounds(nu, n, a)
            lowest_scale = bessel_yv_zero(nu, 2.0 * n - 1.0) / b
            return bessel_yv(nu, a * lowest_scale) >= -_HIGHEST_ABS_FUNCTION_VALUE

    test_cases = (
        # Y_(1/2)(x) = -sqrt(2/(pi*x))*cos(x), whose zeros are the odd multiples of pi/2
        FormulaTestCase.value(params={"nu": 0.5, "n": 1.0, "a": 0.25}, x=0.5 * math.pi, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"nu": 0.5, "n": 1.0, "a": 0.25}, x=math.pi, c=0.0, expected=math.sqrt(2.0) / math.pi, rtol=1e-14
        ),
        # c = -2*log(2) at n = 2 scales x by 2
        FormulaTestCase.value(
            params={"nu": 0.5, "n": 2.0, "a": 0.25},
            x=0.5 * math.pi,
            c=-2.0 * math.log(2.0),
            expected=math.sqrt(2.0) / math.pi,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"nu": -0.5, "n": 1.0, "a": 0.25}),
        FormulaTestCase.invalid(params={"nu": 20.5, "n": 1.0, "a": 0.25}),
        FormulaTestCase.invalid(params={"nu": 0.5, "n": 0.0, "a": 0.25}),
        FormulaTestCase.invalid(params={"nu": 0.5, "n": 1.5, "a": 0.25}),
        FormulaTestCase.invalid(params={"nu": 0.5, "n": 2.0**37, "a": 0.25}),
        FormulaTestCase.invalid(params={"nu": 0.5, "n": 1.0, "a": 0.0}),  # the lower bound on the pole
        FormulaTestCase.invalid(params={"nu": 0.5, "n": 1.0, "a": 2.0}),  # the lower bound right of the 1st zero
        FormulaTestCase.invalid(
            params={"nu": 20.0, "n": 1.0, "a": 2.0**-30}
        ),  # the function too large next to the pole
        FormulaTestCase.interval_bounds(params={"nu": 0.5, "n": 1.0, "a": 0.25}, expected=(0.25, math.pi)),
        FormulaTestCase.interval_bounds(params={"nu": 0.5, "n": 4.0, "a": 0.25}, expected=(0.25, 7.0 * math.pi)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BesselFunctionOfTheSecondKindPresentation(FormulaPresentation, formula=BesselFunctionOfTheSecondKind):
    """This class declares what a reader sees of `BesselFunctionOfTheSecondKind`."""

    param_presentations = (
        ParamPresentation("nu", latex_symbol=r"\nu", meaning=r"The order of $Y_{\param{nu}}$."),
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning="The number of crests in the interval, which ends next to the top of the last one.",
        ),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning="The lower bound of the interval, which is also its distance from the pole at 0.",
        ),
    )
    expression = r"Y_{\param{nu}}\left(\x e^{-\c / \param{n}}\right)"
    interval = (
        r"\left[\param{a}, \frac{1}{2} \left(y_{\param{nu},2 \param{n} - 1} + y_{\param{nu},2 \param{n}}\right)\right]"
    )
    summary = (
        "The Bessel function of the 2nd kind of a real order, on an interval that starts next to its pole at 0. The "
        "function rises from the pole and then oscillates in waves that slowly get lower. The interval holds from 1 to "
        "very many roots."
    )
    notes = (
        r"$Y_{\param{nu}}$ is the Bessel function of the 2nd kind of order $\param{nu}$, and $y_{\param{nu},m}$ its "
        r"$m$-th positive zero. The interval holds $2 \param{n} - 1$ of these zeros.",
        r"The upper bound follows from the number of crests $\param{n}$, because $f$ is negative at the lower bound: "
        r"at a round upper bound it would often be negative too, and so have the same sign at both bounds.",
        r"The formula scales $\x$ by a factor that depends on $\c$, so that the pole at 0 never moves into the "
        r"interval. The division of $\c$ by $\param{n}$ gives $\c$ about the same effect on the last waves of every "
        "interval.",
    )
    param_conditions = (
        r"$0 \le \param{nu} \le 20$",
        r"$\param{n}$ is an integer from 1 to $2^{36}$",
        r"$0 < \param{a} < y_{\param{nu},1}$, so that the lower bound lies between the pole and the first zero",
        r"$|f|$ stays at or below $10^{150}$ at the lower bound for every $\c$, because some solvers square the "
        "function's values",
    )
    effect_of_c = ScalesX()
