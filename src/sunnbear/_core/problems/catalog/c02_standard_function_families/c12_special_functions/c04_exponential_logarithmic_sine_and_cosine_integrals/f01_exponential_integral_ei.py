"""This formula is the exponential integral Ei on an interval around its zero, ``Ei(x*exp(-c))``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX
from sunnbear._core.utils.math_functions import exponential_integral_ei

# Above 700, the interval would hold values of Ei close to overflowing float64.
_LARGEST_B = 700.0


class ExponentialIntegralEi(Formula):
    """`ExponentialIntegralEi` is ``Ei(x*exp(-c))`` on the interval ``[a, b]``.

    On ``x > 0``, ``Ei`` rises from minus infinity at its logarithmic singularity at 0, where it is about
    ``gamma + ln(x)``, through its only zero at 0.3725, and grows as ``exp(x)/x`` for a large ``x``.

    ``a`` and ``b`` are the bounds of the interval, with the zero between them. ``a`` is also the distance of the
    interval from the singularity.

    ``c`` scales x about the singularity, so the root lies at ``exp(c)`` times the zero of ``Ei``, while the
    singularity stays outside the interval. A shift of x would move the singularity into the interval: ``Ei`` goes to
    minus infinity on both sides of 0, so the function would keep its sign at the lower bound.

    References:
        - NIST Digital Library of Mathematical Functions, §6.2 for the definition, and §6.13 for the zero.
          https://dlmf.nist.gov/6.2
    """

    number = (2, 12, 4, 1)
    name = "Exponential integral Ei"
    param_names = ("a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float) -> float:
        """Evaluate ``Ei(x*exp(-c))``; `exponential_integral_ei` keeps its relative accuracy next to the zero."""
        return exponential_integral_ei(x * math.exp(-c))

    def interval_bounds(self, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps both bounds.

        ``a`` runs from 2^-6, next to the singularity, to 2^-2, next to the zero. ``b`` runs from 2^-1, next to the
        zero, to 2^5, where ``Ei`` is about 2.6e12; the empirical difficulty index (EDI) rises with ``b``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("a", -6.0, -2.0, 2.0, ParamNotation.POW2),
                    ParamAxis("b", -1.0, 5.0, 1.0, ParamNotation.POW2),
                ),
                summary=r"$\param{a}$ from $2^{-6}$ to $2^{-2}$, and $\param{b}$ from $2^{-1}$ to $2^5$.",
            ),
        )

    def is_param_tuple_valid(self, a: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not 0.0 < a < b <= _LARGEST_B:
            return False
        else:
            return exponential_integral_ei(a) < 0.0 < exponential_integral_ei(b)

    test_cases = (
        FormulaTestCase.value(params={"a": 0.25, "b": 2.0}, x=1.0, c=0.0, expected=1.8951178163559368, rtol=1e-14),
        # c scales x: the value at 2*exp(0.5) and c = 0.5 is Ei(2)
        FormulaTestCase.value(
            params={"a": 0.25, "b": 2.0}, x=2.0 * math.exp(0.5), c=0.5, expected=4.954234356001890, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"a": 0.0, "b": 2.0}),  # the singularity on the lower bound
        FormulaTestCase.invalid(params={"a": 0.5, "b": 2.0}),  # the zero below the interval
        FormulaTestCase.invalid(params={"a": 0.125, "b": 0.25}),  # the zero above the interval
        FormulaTestCase.invalid(params={"a": 0.25, "b": 701.0}),  # the upper bound above 700
        FormulaTestCase.interval_bounds(params={"a": 0.25, "b": 2.0}, expected=(0.25, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ExponentialIntegralEiPresentation(FormulaPresentation, formula=ExponentialIntegralEi):
    """This class declares what a reader sees of `ExponentialIntegralEi`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    expression = r"\operatorname{Ei}\left(\x e^{-\c}\right)"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The exponential integral Ei around its only zero, from the logarithmic singularity at 0 to where Ei grows "
        "exponentially."
    )
    notes = (
        r"$\operatorname{Ei}(\x)$ is the exponential integral: the negative of the principal value of the integral "
        r"of $\frac{e^{-t}}{t}$ from $-\x$ to $\infty$.",
        r"$\c$ scales $\x$ about the singularity at 0, so the singularity stays outside the interval. A shift of $\x$ "
        r"would move it inside: $\operatorname{Ei}$ goes to $-\infty$ on both sides of 0, so the function would keep "
        "its sign at the lower bound.",
    )
    param_conditions = (
        r"$\param{a} > 0$ and $\param{b} \le 700$",
        r"the zero of $\operatorname{Ei}$, at about 0.3725, lies inside the interval",
    )
    effect_of_c = ScalesX()
