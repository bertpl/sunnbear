"""This formula is the polylogarithm, ``Li_s(u)``, with ``u`` the shifted or stretched x."""

import math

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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import polylogarithm

# `_HIGHEST_D1` keeps x within the verified range of `polylogarithm`.
_HIGHEST_D1 = 2.0**100


class PolylogarithmParamConditions(ParamConditionsEnum):
    """`PolylogarithmParamConditions` holds the conditions on the parameters of `Polylogarithm`."""

    S_IS_IN_RANGE = r"$-1 \le \param{s} \le 4$; at an order below $-1$, the function has a 2nd root"
    D1_IS_IN_RANGE = r"$0 < \param{d1} \le 2^{100}$"
    FUNCTION_IS_FINITE_AT_UPPER_BOUND = (
        r"$0 \le \param{d2} < 1$, and $\param{d2} > 0$ for $\param{s} \le 1$, so that the function is finite at the "
        "upper bound"
    )


class Polylogarithm(Formula):
    """`Polylogarithm` is ``Li_s(u)`` on ``[-d1, 1 - d2]``, with ``Li_s(u) = u + u^2/2^s + u^3/3^s + ...``.

    ``Li_s`` is real up to ``u = 1``, the upper end of its domain, and has its only root at 0. At ``s = 1``, it is
    ``-ln(1 - u)``.

    - ``s`` is the order, from -1 to 4, the verified range of `polylogarithm`. The order decides how the
      function behaves at both ends of the interval:

      - at 1, the function goes to infinity for ``s <= 1`` and is finite for ``s > 1``, with an infinite slope there for
        ``s <= 2``;
      - far to the left, the function is flatter for a lower order, and for ``s < 0`` it goes back toward 0 as ``u``
        goes to minus infinity.

      At an order below -1, the function has a 2nd root.
    - ``d1`` is the distance from the root to the lower bound, above 0 and at most 2^100.
    - ``d2`` is the distance from the upper bound to the end of the domain at 1. This distance is less than 1, and may
      be 0 only for ``s > 1``, where the function is finite at 1.

    ``c`` moves the root to ``x = c``. ``u`` is x, shifted for ``c >= 0`` and stretched about 1 for ``c < 0``, so that
    the end of the domain at 1 never moves into the interval.

    References:
        - NIST Digital Library of Mathematical Functions, §25.12(ii). https://dlmf.nist.gov/25.12
    """

    number = (2, 7, 13, 2)
    name = "Polylogarithm"
    stable_id = "u1c7puye"
    param_names = ("s", "d1", "d2")
    param_conditions = (PolylogarithmParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, s: float, d1: float, d2: float) -> float:
        """Evaluate ``Li_s(u)``, with ``u = x - c`` for ``c >= 0`` and ``u = (x - c)/(1 - c)`` for ``c < 0``."""
        if c >= 0.0:
            u = x - c
        else:
            u = (x - c) / (1.0 - c)
        return polylogarithm(u, s)

    def interval_bounds(self, s: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-d1, 1 - d2]``."""
        return (-d1, 1.0 - d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: orders at which the function goes to infinity at 1, and orders at which it stays finite.

        - Orders at which the function goes to infinity at 1: ``s`` from -1 to 1, with ``d2`` from 2^-20 to 1/2.
        - Orders at which the function stays finite at 1: ``s`` from 1.1 to 4, with ``d2 = 0``, so the upper bound is 1.

        In both, ``d1`` goes from 1 to 2^40, because the test problems get harder as the interval reaches further left.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("s", -1.0, 1.0, 0.1),
                    ParamAxis("d1", 0.0, 40.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -20.0, -1.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=200,
                summary=(
                    "The function goes to infinity at the upper end of its domain, close to the upper bound. Test "
                    "problems get harder as the interval reaches further left."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("s", 1.1, 4.0, 0.1),
                    ParamAxis("d1", 0.0, 40.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 0.0, 0.0, 1.0),
                ),
                n_tuples=170,
                summary=(
                    "The interval includes the upper end of the function's domain, where the function stays finite. "
                    "For the lower orders, its slope is infinite there."
                ),
            ),
        )

    def check_param_tuple_validity(self, s: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = PolylogarithmParamConditions
        if not -1.0 <= s <= 4.0:
            return ParamTupleValidity.invalid(conditions.S_IS_IN_RANGE)
        elif not 0.0 < d1 <= _HIGHEST_D1:
            return ParamTupleValidity.invalid(conditions.D1_IS_IN_RANGE)
        elif not (0.0 <= d2 < 1.0 and (d2 > 0.0 or s > 1.0)):
            return ParamTupleValidity.invalid(conditions.FUNCTION_IS_FINITE_AT_UPPER_BOUND)
        else:
            return ParamTupleValidity.valid()

    test_cases = (
        FormulaTestCase.value(params={"s": 1.5, "d1": 8.0, "d2": 0.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"s": 1.5, "d1": 8.0, "d2": 0.0}, x=0.25, c=0.25, expected=0.0),
        FormulaTestCase.value(params={"s": 1.5, "d1": 8.0, "d2": 0.0}, x=-0.25, c=-0.25, expected=0.0),
        # Li_1(u) = -ln(1 - u)
        FormulaTestCase.value(
            params={"s": 1.0, "d1": 8.0, "d2": 0.25}, x=-7.0, c=0.0, expected=-math.log(8.0), rtol=1e-14
        ),
        # Li_-1(u) = u/(1 - u)^2
        FormulaTestCase.value(params={"s": -1.0, "d1": 8.0, "d2": 0.25}, x=-3.0, c=0.0, expected=-3.0 / 16.0),
        # Li_2(-1) = -pi^2/12
        FormulaTestCase.value(
            params={"s": 2.0, "d1": 8.0, "d2": 0.0}, x=-1.0, c=0.0, expected=-(math.pi**2) / 12.0, rtol=1e-14
        ),
        # the end of the domain at 1 stays in place for c < 0, and Li_2(1) = zeta(2) = pi^2/6
        FormulaTestCase.value(
            params={"s": 2.0, "d1": 8.0, "d2": 0.0}, x=1.0, c=-0.5, expected=math.pi**2 / 6.0, rtol=1e-14
        ),
        # c = -1 stretches x about 1 by the factor 1/2, so x = -7 is u = -3
        FormulaTestCase.value(
            params={"s": 1.0, "d1": 8.0, "d2": 0.25}, x=-7.0, c=-1.0, expected=-math.log(4.0), rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"s": -1.1, "d1": 1.0, "d2": 0.5}),  # the function has a 2nd root
        FormulaTestCase.invalid(params={"s": 4.1, "d1": 1.0, "d2": 0.5}),
        FormulaTestCase.invalid(params={"s": 1.5, "d1": 0.0, "d2": 0.0}),  # the root lies on a bound
        FormulaTestCase.invalid(params={"s": 1.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"s": 1.5, "d1": 2.0**101, "d2": 0.0}),
        FormulaTestCase.invalid(params={"s": 1.0, "d1": 1.0, "d2": 0.0}),  # the function is infinite at the upper bound
        FormulaTestCase.invalid(params={"s": 1.5, "d1": 1.0, "d2": -0.5}),  # the function is not real right of 1
        FormulaTestCase.interval_bounds(params={"s": 0.5, "d1": 8.0, "d2": 0.25}, expected=(-8.0, 0.75)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class PolylogarithmPresentation(FormulaPresentation, formula=Polylogarithm):
    """This class declares what a reader sees of `Polylogarithm`."""

    param_presentations = (
        ParamPresentation("s", latex_symbol="s", meaning=r"The order of $\operatorname{Li}_{\param{s}}$."),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root, at 0, to the lower bound."),
        ParamPresentation(
            "d2",
            latex_symbol="d_2",
            meaning="The distance from the upper bound to 1, the upper end of the function's domain.",
        ),
    )
    definitions = (
        (
            r"\tmp{u}",
            r"\begin{cases} \x - \c & \text{for}\: \c \ge 0 \\ \frac{\x - \c}{1 - \c} & \text{for}\: \c < 0 "
            r"\end{cases}",
        ),
    )
    expression = r"\operatorname{Li}_{\param{s}}(\tmp{u})"
    interval = r"[-\param{d1}, 1 - \param{d2}]"
    summary = (
        "The polylogarithm of a real order, a family of functions that contains the logarithm, with 1 root, at 0. The "
        "order decides whether the function goes to infinity at the upper end of its domain, and how flat it is far to "
        "the left."
    )
    notes = (
        r"$\operatorname{Li}_{\param{s}}$ is the polylogarithm of order $\param{s}$, "
        r"$$\operatorname{Li}_{\param{s}}(\x) = \sum_{k=1}^{\infty} \frac{\x^k}{k^{\param{s}}}$$ for $|\x| < 1$, and "
        r"the analytic continuation of that sum for $\x \le -1$. For $\param{s} = 1$, it is $-\ln(1 - \x)$.",
        r"At $\x = 1$, the function goes to infinity for $\param{s} \le 1$. For a higher order, it stays finite there, "
        r"with an infinite slope for $\param{s} \le 2$.",
        r"The root lies at $\x = \c$. For every $\c$, the root is the same point of the curve: the point that lies at "
        r"$\x = 0$ when $\c = 0$.",
        r"For $\c < 0$, a shift by $\c$ would move the end of the function's domain toward the upper bound, so $\x$ is "
        r"stretched about that end instead, which then stays at $\x = 1$.",
        r"Except close to 0, where the sum converges fast, the function is computed from an integral whose integrand "
        r"is positive: $$\operatorname{Li}_{\param{s}}(\x) = \frac{\x}{(1 - \x) \Gamma(\param{s} + 1)} "
        r"\int_{-\infty}^{\infty} \frac{\ln\left(1 + (1 - \x) e^t\right)^{\param{s}} e^t}{(1 + e^t)^2} \, dt.$$ For "
        r"$\param{s} = -1$, where this form is undefined, the function is $\frac{\x}{(1 - \x)^2}$.",
    )
    effect_of_c = ShiftsOrStretchesX()
