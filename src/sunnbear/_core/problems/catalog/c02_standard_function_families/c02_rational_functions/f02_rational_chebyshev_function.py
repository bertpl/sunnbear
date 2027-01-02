"""This formula is the rational Chebyshev function ``T_n((u - 1)/(u + 1))`` of ``u = x/(1 + c)``, for an odd ``n``."""

import math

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX


class RationalChebyshevFunctionParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `RationalChebyshevFunction`."""

    N_IS_ODD_AND_POSITIVE = r"$\param{n}$ is an odd integer of at least 1, so that $f$ is negative at the lower bound"
    B_IS_BEYOND_LAST_ROOT = (
        r"$\param{b} > \tan\left(\frac{\pi}{4 \param{n}}\right)^{-2}$, so that the interval holds all roots"
    )


class RationalChebyshevFunction(Formula):
    """`RationalChebyshevFunction` is ``T_n((u - 1)/(u + 1))`` at ``u = x/(1 + c)``, on ``[0, b]``.

    ``T_n`` is the Chebyshev polynomial of the 1st kind. The map ``(u - 1)/(u + 1)`` takes ``u`` from 0 to infinity to
    the interval from -1 to 1, so the function oscillates between -1 and 1 over all positive ``u``.

    At ``c = 0``, its ``n`` roots are ``tan((2*k - 1)*pi/(4*n))^2`` for ``k = 1 .. n``, which spread over more decades
    of x as ``n`` grows. Beyond the last root, the function rises slowly toward 1.

    - ``n`` is the degree, an odd integer of at least 1. For an odd ``n`` the function is -1 at 0.
    - ``b`` is the upper bound of the interval. It lies right of the last root, so the interval holds all ``n`` roots.

    ``c`` scales x, so every root moves by the factor ``1 + c``, and the interval can start at 0, the lower end of the
    function's domain, for every ``c``.

    References:
        - Boyd, J. P. (1987). Orthogonal rational functions on a semi-infinite interval. Journal of Computational
          Physics 70(1), 63-88. https://doi.org/10.1016/0021-9991(87)90002-7
    """

    number = (2, 2, 2)
    name = "Rational Chebyshev function"
    stable_id = "ytjrjp93"
    param_names = ("n", "b")
    param_conditions = (RationalChebyshevFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, b: float) -> float:
        """Evaluate ``T_n((u - 1)/(u + 1))`` at ``u = x/(1 + c)``, as a cosine.

        ``b`` sets only the interval.
        """
        # With u = tan(t/2)^2, (u - 1)/(u + 1) is -cos(t), and T_n(-cos(t)) is -cos(n*t) for an odd n. The cosine costs
        # the same for every n.
        u = x / (1.0 + c)
        if u <= 1.0:
            return -math.cos(2.0 * n * math.atan(math.sqrt(u)))
        else:
            # This form equals -cos(2*n*atan(sqrt(u))) for an odd n.
            #
            # For a large u, atan(sqrt(u)) is so close to pi/2 that it rounds to the same float for many neighboring
            # values of x. For a large n, -cos(2*n*atan(sqrt(u))) would then be constant on a band around the last root
            # that is wider than the benchmark's xtol.
            return math.cos(2.0 * n * math.atan(1.0 / math.sqrt(u)))

    def interval_bounds(self, n: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: few roots, up to 15, and many roots, up to about 2^20.

        In both recipes ``b`` goes far beyond the last root, to 2^45 and 2^60, because the test problems get harder with
        ``b``, not with ``n``. Tuples with ``b`` left of the last root are invalid.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 15.0, 2.0),
                    ParamAxis("b", 1.0, 45.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The interval holds all roots, up to 15, and reaches up to extremely far beyond the last one. "
                    "Test problems get harder as the interval reaches further."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 4.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("b", 9.0, 60.0, 1.0, ParamNotation.POW2),
                ),
                n_tuples=220,
                summary=(
                    r"The interval holds many roots, up to about a million, spread over many decades of $\x$. Test "
                    "problems get harder as the interval reaches further beyond the last root."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = RationalChebyshevFunctionParamConditions
        if not (n >= 1.0 and n % 2.0 == 1.0):
            return ParamTupleValidity.new_invalid(conditions.N_IS_ODD_AND_POSITIVE)

        # the root at k = n is tan(pi/2 - pi/(4*n))^2, which equals 1/tan(pi/(4*n))^2
        last_root = 1.0 / math.tan(math.pi / (4.0 * n)) ** 2
        if not b > last_root:
            return ParamTupleValidity.new_invalid(conditions.B_IS_BEYOND_LAST_ROOT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "b": 4.0}, x=3.0, c=0.0, expected=0.5),  # (3 - 1)/(3 + 1)
        # T_3(y) = 4*y^3 - 3*y at y = 1/2
        FormulaTestCase.value(params={"n": 3.0, "b": 64.0}, x=3.0, c=0.0, expected=-1.0),
        FormulaTestCase.value(params={"n": 3.0, "b": 64.0}, x=0.0, c=0.0, expected=-1.0),  # the lower bound
        FormulaTestCase.value(params={"n": 3.0, "b": 64.0}, x=1.0, c=0.0, expected=0.0),  # the middle root
        FormulaTestCase.value(params={"n": 3.0, "b": 64.0}, x=1.5, c=0.5, expected=0.0),  # the middle root, at 1 + c
        FormulaTestCase.value(params={"n": 3.0, "b": 64.0}, x=0.0, c=0.5, expected=-1.0),  # c leaves 0 in place
        FormulaTestCase.invalid(params={"n": 2.0, "b": 64.0}),  # an even degree
        FormulaTestCase.invalid(params={"n": 2.5, "b": 64.0}),
        FormulaTestCase.invalid(params={"n": -1.0, "b": 64.0}),
        FormulaTestCase.invalid(params={"n": 3.0, "b": 13.0}),  # left of the last root, at about 13.93
        FormulaTestCase.interval_bounds(params={"n": 3.0, "b": 64.0}, expected=(0.0, 64.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RationalChebyshevFunctionPresentation(FormulaPresentation, formula=RationalChebyshevFunction):
    """This class declares what a reader sees of `RationalChebyshevFunction`."""

    param_presentations = (
        ParamPresentation(
            "n", latex_symbol="n", meaning="The degree of the Chebyshev polynomial, and the number of roots."
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{u}", r"\frac{\x}{1 + \c}"),)
    expression = r"T_{\param{n}}\left(\frac{\tmp{u} - 1}{\tmp{u} + 1}\right)"
    interval = r"[0, \param{b}]"
    summary = (
        "A Chebyshev polynomial stretched over all positive numbers. Its waves have equal height, its roots spread "
        "over more decades at a higher degree, and beyond the last root the function rises slowly toward 1."
    )
    notes = (
        r"$T_{\param{n}}$ is the Chebyshev polynomial of the 1st kind. For $\tmp{u} \le 1$, $f$ is computed as "
        r"$$-\cos\left(2 \param{n} \arctan\left(\sqrt{\tmp{u}}\right)\right),$$ which equals the expression for the "
        r"odd $\param{n}$ that the formula accepts, and takes the same time to compute at every $\param{n}$.",
        r"For $\tmp{u} > 1$, $f$ is computed as $$\cos\left(2 \param{n} "
        r"\arctan\left(\frac{1}{\sqrt{\tmp{u}}}\right)\right).$$ For a large $\tmp{u}$, "
        r"$\arctan\left(\sqrt{\tmp{u}}\right)$ rounds to the same value on a band of $\x$, so the computation for "
        r"$\tmp{u} \le 1$ would make $f$ constant on a band around its last root.",
        r"The roots lie at $\tmp{u} = \tan\left(\frac{(2k - 1) \pi}{4 \param{n}}\right)^2$ for $k = 1, 2, \ldots, "
        r"\param{n}$.",
        r"$\c$ scales $\x$, so that the interval can start at 0, the lower end of the function's domain, for every "
        r"$\c$.",
    )
    effect_of_c = ScalesX()
