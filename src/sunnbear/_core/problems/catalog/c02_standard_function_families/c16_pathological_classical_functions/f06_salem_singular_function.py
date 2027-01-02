"""This formula is Salem's singular function minus a level: increasing, with a derivative of 0 almost everywhere."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamCoupledGrid,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class SalemSingularFunctionParamConditions(ParamConditionsEnum):
    """`SalemSingularFunctionParamConditions` holds the conditions on the parameters of `SalemSingularFunction`."""

    Q_IS_BETWEEN_0_AND_ONE_HALF = r"$0 < \param{q} < \frac{1}{2}$"
    D_IS_BETWEEN_0_AND_1 = r"$0 < \param{d} < 1$"


class SalemSingularFunction(Formula):
    """`SalemSingularFunction` is ``L_q(x - c) - d`` on ``[0, 1]``, with Salem's singular function ``L_q``.

    On ``[0, 1]``, ``L_q`` is the function with ``L_q(u/2) = q*L_q(u)`` and ``L_q((1 + u)/2) = q + (1 - q)*L_q(u)``:
    on each dyadic interval, ``L_q`` makes the share ``q`` of its rise over that interval on the left half, and the
    share ``1 - q`` on the right half.

    For ``u = sum(k >= 1) t_k*2^-k`` in binary, this gives ``L_q(u) = sum(k >= 1) t_k*q^(k - s_(k-1))*(1 - q)^s_(k-1)``,
    with ``s_k = t_1 + … + t_k``. ``L_q`` is continuous and strictly increasing, with a derivative of 0 almost
    everywhere for ``q != 1/2``; ``L_(1/2)`` is the identity, and ``L_q(1/2) = q``.

    Half the derivative of ``L_q(u)`` with respect to ``q``, at ``q = 1/2``, is the blancmange curve,
    `TakagiLandsbergFunction` at ``r = 2`` and ``alpha = 1``.

    Above a dyadic x-value ``p``, ``L_q(p + delta) - L_q(p)`` shrinks as ``delta^(log2(1/q))``, a power above 1, so
    ``L_q`` is flat on the right of ``p``; on its left, ``L_q`` is steep.

    ``L_q`` maps ``[0, 1]`` onto ``[0, 1]``, so f rises from ``-d`` to ``1 - d`` on the interval. Beyond it,
    ``L_q(u + 1) = L_q(u) + 1``, so f stays increasing when ``c`` shifts it.

    - ``q`` lies strictly between 0 and 1/2. ``L_(1 - q)(u) = 1 - L_q(1 - u)``, so ``(q, d)`` and ``(1 - q, 1 - d)``
      give mirror images of each other. The formula names the parameter ``q``, because ``a`` names only an interval's
      lower bound in sunnbear. The references below write the parameter in other ways:

      - Salem as ``lambda0``, with ``lambda1 = 1 - lambda0``;
      - Berg and Krüppel as ``a``, and their own ``q`` stands for ``(1 - a)/a``;
      - Allaart and Kawamura as ``r``.
    - ``d`` is the level, strictly between 0 and 1.

    ``c`` shifts x by ``c`` itself.

    The formula has no tiny linear term. f is summed from ``-d`` on, so where the leading terms of ``L_q(u)`` add up to
    ``d``, they cancel it exactly. In that case the root lies at a dyadic x-value, on whose right f is about a power of
    the distance to the root, never exactly 0 down to the distance that bisection's 40 halvings of the interval
    resolve.

    References:
        - Salem, R. (1943). On some singular monotonic functions which are strictly increasing. Transactions of the
          American Mathematical Society 53(3), 427-439. Its section 2 constructs the function and gives its sum over
          the binary digits, formula (3), which ``parametrized_fun`` evaluates.
          https://doi.org/10.1090/S0002-9947-1943-0007929-6
        - Berg, L. and Krüppel, M. (2000). De Rham's singular function and related functions. Zeitschrift für Analysis
          und ihre Anwendungen 19(1), 227-237. Its system (1.1) gives the functional equations of ``L_q(u/2)`` and
          ``L_q((1 + u)/2)``, and its section 1 the name de Rham's function. https://doi.org/10.4171/ZAA/947
        - Allaart, P. C. and Kawamura, K. (2011/2012). The Takagi function: a survey. Real Analysis Exchange 37(1),
          1-54. Its section 1.2 and equation (5.4) give the names Lebesgue's singular function, Salem's function and
          the Riesz-Nagy function, and equation (5.6) the derivative in ``q`` at ``q = 1/2``, which is twice the
          blancmange curve.
          https://doi.org/10.14321/realanalexch.37.1.0001
    """

    number = (2, 16, 6)
    name = "Salem singular function"
    stable_id = "o2wldyi8"
    param_names = ("q", "d")
    param_conditions = (SalemSingularFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, q: float, d: float) -> float:
        """Evaluate ``L_q(x - c) - d``, binary digit by binary digit of the fractional part of ``x - c``.

        Doubling the fractional part ``t`` and subtracting 1 are exact, so every digit is exact, and ``t`` reaches 0
        after at most 1074 doublings, the most binary digits that a float in ``[0, 1)`` has. The sum stops early once
        ``scale``, the most that the remaining terms add up to, is below 1e-300.
        """
        u = x - c
        whole = float(math.floor(u))
        t = u - whole
        # the sum starts at -d, so that leading terms that add up to d cancel it exactly
        total = -d
        scale = 1.0
        while t != 0.0 and scale >= 1e-300:
            t = 2.0 * t
            if t >= 1.0:
                total += scale * q
                scale *= 1.0 - q
                t -= 1.0
            else:
                scale *= q
        return total + whole

    def interval_bounds(self, q: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, 1]``."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the sweep of ``q`` at ``d = q``, and 2 spread subsets of the pairs of ``q`` and ``d``.

        - The sweep of ``q`` at ``d = q``, which puts the root at the dyadic 1/2 for each ``q``: from 0.01 to 0.49, all
          of ``q``'s range on a grid of 0.005. At a given ``q``, every dyadic root gives about the same evaluation
          counts, so the recipe uses only the root 1/2.
        - The subsets pair ``q`` from 0.01 to 0.49 on a grid of 0.01 with levels on 2 grids, 1 logarithmic and 1
          linear; 1 axis of ``d`` cannot hold both, so each grid has its own subset:

          - small levels: 500 pairs with ``d`` from 10^-12 to 10^-1, in steps of 0.2 in log10. A small level puts the
            root near 0, where ``L_q(u)`` rises as ``u^log2(1/q)``, so at ``q = 1/4`` the root of ``d = 10^-12`` lies
            about 10^-6 above the lower bound;
          - levels across ``(0, 1)``: 400 pairs with ``d`` from 0.05 to 0.95, in steps of 0.025.
        - Where the root lies within about 2^-32 of a bound, calibration finds no c-range, for a few of the subsets'
          pairs:

          - at a large ``q`` with a tiny level, where ``d`` lies below about ``L_q(2^-32) = q^32``;
          - at a small ``q`` with a large level, where ``d`` lies above about ``L_q(1 - 2^-32) = 1 - (1 - q)^32``.
        """
        return (
            ParamCoupledGrid(
                axes=(ParamAxis("q", 0.01, 0.49, 0.005), ParamAxis("d", 0.01, 0.49, 0.005)),
                summary=(
                    "The root lies at the center, with the function steep on its left and flat on its right, from "
                    "slightly to extremely so. The stronger that contrast, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("q", 0.01, 0.49, 0.01), ParamAxis("d", -12.0, -1.0, 0.2, ParamNotation.POW10)),
                n_tuples=500,
                summary=(
                    "The level lies just above the function's value at the lower bound. Test problems get harder at "
                    "lower levels, and for functions further from a straight line."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("q", 0.01, 0.49, 0.01), ParamAxis("d", 0.05, 0.95, 0.025)),
                n_tuples=400,
                summary=(
                    "The level lies anywhere between the function's values at the 2 bounds, except very close to them. "
                    "The further the function is from a straight line, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, q: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SalemSingularFunctionParamConditions
        if not 0.0 < q < 0.5:
            return ParamTupleValidity.new_invalid(conditions.Q_IS_BETWEEN_0_AND_ONE_HALF)
        elif not 0.0 < d < 1.0:
            return ParamTupleValidity.new_invalid(conditions.D_IS_BETWEEN_0_AND_1)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"q": 0.25, "d": 0.5}, x=0.5, c=0.0, expected=0.25 - 0.5),  # L_q(1/2) = q
        FormulaTestCase.value(params={"q": 0.25, "d": 0.5}, x=0.75, c=0.0, expected=0.25 + 0.75 * 0.25 - 0.5),
        FormulaTestCase.value(params={"q": 0.25, "d": 0.5}, x=0.25, c=0.0, expected=0.25 * 0.25 - 0.5),
        FormulaTestCase.value(params={"q": 0.25, "d": 0.5}, x=1.0, c=0.0, expected=0.5),
        FormulaTestCase.value(params={"q": 0.1, "d": 0.1}, x=0.5, c=0.0, expected=0.0, atol=0.0),  # the root at 1/2
        FormulaTestCase.value(params={"q": 0.25, "d": 0.5}, x=0.75, c=0.25, expected=0.25 - 0.5),  # c moves it
        FormulaTestCase.value(params={"q": 0.25, "d": 0.5}, x=0.0, c=0.5, expected=-1.0 + 0.25 - 0.5),  # L_q(-1/2)
        # the sum stops once the remaining terms are below 1e-300, after 499 digits 0 at q = 0.25
        FormulaTestCase.value(params={"q": 0.25, "d": 0.5}, x=2.0**-1000, c=0.0, expected=-0.5),
        FormulaTestCase.invalid(params={"q": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"q": 0.5, "d": 0.5}),
        FormulaTestCase.invalid(params={"q": 0.25, "d": 0.0}),
        FormulaTestCase.invalid(params={"q": 0.25, "d": 1.0}),
        FormulaTestCase.interval_bounds(params={"q": 0.25, "d": 0.5}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SalemSingularFunctionPresentation(FormulaPresentation, formula=SalemSingularFunction):
    """This class declares what a reader sees of `SalemSingularFunction`."""

    param_presentations = (
        ParamPresentation(
            "q",
            latex_symbol="q",
            meaning=(
                r"Salem's parameter, the share of each dyadic interval's rise on its left half; at $\param{q} = "
                r"\frac{1}{2}$, the function would be the identity."
            ),
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The level, which the singular function takes at the root."),
    )
    definitions = (
        (r"\tmp{u}", r"\x - \c"),
        (r"\tmp{t}_k", r"\lfloor 2^k \tmp{u} \rfloor - 2 \lfloor 2^{k - 1} \tmp{u} \rfloor"),
        (r"\tmp{s}_k", r"\tmp{t}_1 + \cdots + \tmp{t}_k"),
    )
    expression = (
        r"\lfloor \tmp{u} \rfloor + \sum_{k \ge 1} \tmp{t}_k \param{q}^{k - \tmp{s}_{k - 1}} "
        r"(1 - \param{q})^{\tmp{s}_{k - 1}} - \param{d}"
    )
    interval = "[0, 1]"
    summary = (
        "Salem's singular function minus a level: increasing, with a derivative of 0 almost everywhere, so that "
        "it is flat next to almost every x-value and steep next to a few, with 1 root."
    )
    notes = (
        (
            r"$f$ is summed from $-\param{d}$ on, so near a root at which the leading terms add up to "
            r"$\param{d}$, $f$ is a power of the distance to the root, never exactly 0 at bisection's resolution; "
            "the formula needs no tiny linear term."
        ),
        (
            "The function is also known as de Rham's function, Lebesgue's singular function and the Riesz-Nagy "
            "function; the name Lebesgue's singular function also stands for the Cantor function in some sources."
        ),
        (
            r"Half the derivative of the singular function with respect to $\param{q}$, at "
            r"$\param{q} = \frac{1}{2}$, is the blancmange curve, which is the Takagi-Landsberg function at "
            r"$r = 2$, $\alpha = 1$ (Hata and Yamaguti)."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
