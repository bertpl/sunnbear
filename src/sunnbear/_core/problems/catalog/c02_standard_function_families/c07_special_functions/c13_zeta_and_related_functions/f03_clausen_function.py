"""This formula is the Clausen function, ``Cl_s(x - c)``, on an interval with 1 or more of its zeros."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import clausen_function

# `_HIGHEST_N_PERIODS` keeps x within the verified range of `clausen_function`.
_HIGHEST_N_PERIODS = 2.0**36


class ClausenFunctionParamConditions(ParamConditionsEnum):
    """`ClausenFunctionParamConditions` holds the conditions on the parameters of `ClausenFunction`."""

    S_IS_IN_RANGE = r"$1 < \param{s} \le 4$; at $\param{s} = 1$, the function would jump at the multiples of $2 \pi$"
    N_IS_INTEGER_IN_RANGE = r"$\param{n}$ is an integer from 0 to $2^{36}$"
    DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING = (
        r"$0 < \param{d1} < \pi$ and $0 < \param{d2} < \pi$, so that no further root lies in the interval"
    )


class ClausenFunction(Formula):
    """`ClausenFunction` is ``Cl_s(x - c)`` on ``[-d1, 2*n*pi + d2]``, with ``Cl_s(x) = sin(x) + sin(2*x)/2^s + ...``.

    The Clausen function is a wave with the period ``2*pi``, whose zeros are the multiples of ``pi``.

    - ``s`` is the order, above 1 and at most 4, the highest order for which `clausen_function` is verified. As ``s``
      nears 1, the wave becomes a sawtooth that jumps at every even multiple of ``pi``; a higher order makes it a sine.
      Up to an order of 2, the slope at every even multiple of ``pi`` is infinite.
    - ``n`` is the number of periods between the first and the last root, an integer from 0 to 2^36, so the interval
      holds ``2*n + 1`` roots.
    - ``d1`` is the distance from the first root, at 0, to the lower bound, and ``d2`` is the distance from the last
      root to the upper bound. Both are below ``pi``, so that no further root lies in the interval.

    ``c`` shifts x, so the roots lie at the multiples of ``pi``, plus ``c``.

    References:
        - NIST Digital Library of Mathematical Functions, §25.12, for the polylogarithm ``Li_s``, whose imaginary part
          at ``exp(i*x)`` is ``Cl_s(x)``. https://dlmf.nist.gov/25.12
    """

    number = (2, 7, 13, 3)
    name = "Clausen function"
    stable_id = "d3z42y2r"
    param_names = ("s", "n", "d1", "d2")
    param_conditions = (ClausenFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, s: float, n: float, d1: float, d2: float) -> float:
        """Evaluate ``Cl_s(x - c)``."""
        return clausen_function(x - c, s)

    def interval_bounds(self, s: float, n: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[-d1, 2*n*pi + d2]``."""
        return (-d1, 2.0 * n * math.pi + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 root, and many roots, both for the orders from 1.1 to 3.

        - 1 root: ``n = 0``, with ``d1`` and ``d2`` from 1/4 to 3.
        - Many roots: ``n`` from 1 to 2^20. More roots than that add little to the difficulty of the test problems.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("s", 1.1, 3.0, 0.1),
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.25, 3.0, 0.25),
                    ParamAxis("d2", 0.25, 3.0, 0.25),
                ),
                n_tuples=170,
                summary=(
                    "The interval holds 1 root, which ranges from nearly a jump to a gentle crossing, depending on the "
                    "order. The steeper the root, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("s", 1.1, 3.0, 0.1),
                    ParamAxis("n", 0.0, 20.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d1", 0.5, 2.5, 0.5),
                    ParamAxis("d2", 0.5, 2.5, 0.5),
                ),
                n_tuples=170,
                summary=(
                    "The interval holds from a few to an extremely large number of roots, alternately steep and "
                    "gentle. The steeper the steep roots are, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, s: float, n: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ClausenFunctionParamConditions
        if not 1.0 < s <= 4.0:
            return ParamTupleValidity.new_invalid(conditions.S_IS_IN_RANGE)
        elif not (0.0 <= n <= _HIGHEST_N_PERIODS and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not (0.0 < d1 < math.pi and 0.0 < d2 < math.pi):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE_AND_SHORTER_THAN_ROOT_SPACING)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"s": 1.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"s": 1.5, "n": 0.0, "d1": 1.0, "d2": 1.0}, x=0.25, c=0.25, expected=0.0),
        # Cl_2(pi/2) is Catalan's constant
        FormulaTestCase.value(
            params={"s": 2.0, "n": 0.0, "d1": 1.0, "d2": 2.0},
            x=0.5 * math.pi,
            c=0.0,
            expected=0.915965594177219,
            rtol=1e-13,
        ),
        # Cl_3(x) = pi^2*x/6 - pi*x^2/4 + x^3/12 on [0, 2*pi], so Cl_3(pi/2) = pi^3/32
        FormulaTestCase.value(
            params={"s": 3.0, "n": 0.0, "d1": 1.0, "d2": 2.0},
            x=0.5 * math.pi,
            c=0.0,
            expected=math.pi**3 / 32.0,
            rtol=1e-13,
        ),
        FormulaTestCase.invalid(params={"s": 1.0, "n": 0.0, "d1": 1.0, "d2": 1.0}),  # the function jumps at 0
        FormulaTestCase.invalid(params={"s": 4.5, "n": 0.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"s": 1.5, "n": -1.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"s": 1.5, "n": 0.5, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"s": 1.5, "n": 2.0**37, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"s": 1.5, "n": 0.0, "d1": 0.0, "d2": 1.0}),  # the root lies on a bound
        FormulaTestCase.invalid(
            params={"s": 1.5, "n": 0.0, "d1": 3.25, "d2": 1.0}
        ),  # another root lies in the interval
        FormulaTestCase.invalid(params={"s": 1.5, "n": 0.0, "d1": 1.0, "d2": 3.25}),
        FormulaTestCase.interval_bounds(
            params={"s": 1.5, "n": 2.0, "d1": 1.0, "d2": 0.5}, expected=(-1.0, 4.0 * math.pi + 0.5)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ClausenFunctionPresentation(FormulaPresentation, formula=ClausenFunction):
    """This class declares what a reader sees of `ClausenFunction`."""

    param_presentations = (
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=r"The order. The closer to 1, the steeper the roots at the multiples of $2 \pi$.",
        ),
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The number of periods between the first and the last root. The interval holds $2 \param{n} + 1$ "
            "roots.",
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the first root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the last root to the upper bound."),
    )
    definitions = ((r"\fn{\mathrm{Cl}}(\x)", r"\sum_{k=1}^{\infty} \frac{\sin(k \x)}{k^{\param{s}}}"),)
    expression = r"\fn{\mathrm{Cl}}(\x - \c)"
    interval = r"[-\param{d1}, 2 \pi \param{n} + \param{d2}]"
    summary = (
        "The Clausen function of a real order, a wave whose shape lies between a sawtooth and a sine. Its roots are "
        "alternately steep and gentle, and the steep ones come close to a jump for an order close to 1."
    )
    notes = (
        r"The zeros of $\fn{\mathrm{Cl}}$ are the multiples of $\pi$. At the multiples of $2 \pi$, its slope is "
        r"infinite for $\param{s} \le 2$.",
        r"The sum converges slowly, so the function is computed from an integral whose integrand is positive: "
        r"$$\fn{\mathrm{Cl}}(\x) = \frac{\sin(\x)}{4 \Gamma(\param{s})} \int_0^{\infty} \frac{t^{\param{s} - 1}}"
        r"{\sinh\left(\frac{t}{2}\right)^2 + \sin\left(\frac{\x}{2}\right)^2} \, dt.$$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
