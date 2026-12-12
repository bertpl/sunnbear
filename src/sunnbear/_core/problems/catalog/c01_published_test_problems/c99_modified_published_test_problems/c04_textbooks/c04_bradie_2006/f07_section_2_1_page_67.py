"""This module holds formula f1.99.4.4.7, the modified version of the published formula f1.4.4.7.

A change of formula f1.4.4.7 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ModifiedBradie2006Section21Page67(Formula):
    """This formula is the modified version of formula f1.4.4.7, from Bradie (2006).

    The survey writes the source's function as ``13500*(1 + r/12)^36 + 250*((1 + r/12)^36 - 1)/(r/12) - 25000``, with
    the parameters initial investment, monthly deposit and goal: `13500, 250, 25000` (§2.1); `14000, 250, 25000` and
    `12500, 300, 25000` (2.1-19); the published interval is `[0.01, 0.10]` (§2.1).

    Unknown ``r``, the annual interest rate, compounded monthly over 3 years. ``f(0.01) = -1956.54``, ``f(0.10) =
    3645.91``; bisection to ``5E-6`` gives ``r = 0.0439395`` after 15 iterations. 2.5-20 asks the same for ``13000, 200,
    20000`` and ``13000, 250, 20000``, and gives no interval: since ``13000 + 36*200 = 20200`` already exceeds 20000,
    the goal is met even at ``r = 0``, and both roots are negative, about -0.0041 and -0.0405.

    The parameters ``P``, ``d`` and ``A`` are the initial investment, the monthly deposit and the goal. At ``x = 0``,
    where the published function divides 0 by 0, the formula takes its limit, ``P + 36*d - A``.

    The formula computes the published function in the equivalent form ``expm1(36*log1p(x/12)) * (P + 12*d/x) - (A -
    P)``, on the published interval.

    ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the published interval.

    Some of the published test problems do not satisfy the benchmark suite inclusion conditions, because the conditions
    require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an
    exact 0 of f.

    Near the root, the published function rounds ``1 + x/12`` to float64, which drops the low bits of x, and then
    subtracts the goal, 25000, from a sum near 25000, so that f is exactly 0 at many x-values within about 1e-14 of the
    root.

    ``expm1(36*log1p(x/12))`` computes ``(1 + x/12)**36 - 1`` without rounding ``1 + x/12`` and without the subtraction
    of 1; the form still subtracts ``A - P``, because f is by definition the savings after 3 years minus the goal, and
    the form moves the ``P`` term of the savings into that subtraction.

    The subtraction of ``A - P`` still leaves f exactly 0 at 3 to 10 x-values, all within about 1e-16 of the root, so
    that bisection can still stop early for some values of ``c``, but for none of the values of ``c`` of the shipped
    Monte Carlo tuple set.

    Whether bisection lands on an x-value where f is exactly 0 depends on the parameter tuple and on the sampled values
    of ``c``, so the parameter tuples that the validation stage rejects can change with the sampled values; the formula
    therefore holds every published parameter tuple.
    """

    number = (1, 99, 4, 4, 7)
    name = "Section 2.1 (page 67)"
    param_names = ("P", "d", "A")

    @staticmethod
    def parametrized_fun(x: float, c: float, P: float, d: float, A: float) -> float:
        """Evaluate the published function at ``y = x - c_scale*c``, in an equivalent form with ``expm1`` and ``log1p``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 0.1 * c
        if x == 0.0:
            # at x = 0, the factor ((1 + x/12)^36 - 1)/(x/12) takes its limit 36
            return P + 36.0 * d - A
        else:
            growth_factor_minus_1 = math.expm1(36.0 * math.log1p(x / 12.0))
            return growth_factor_minus_1 * (P + 12.0 * d / x) - (A - P)

    def interval_bounds(self, P: float, d: float, A: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.01, 0.1)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("P", "d", "A"),
                rows=((13500.0, 250.0, 25000.0), (14000.0, 250.0, 25000.0), (12500.0, 300.0, 25000.0)),
                summary="The published parameter values.",
            ),
        )

    test_cases = (
        FormulaTestCase.interval_bounds(params={"P": 14000.0, "d": 250.0, "A": 25000.0}, expected=(0.01, 0.1)),
        FormulaTestCase.value(
            params={"P": 13500.0, "d": 250.0, "A": 25000.0},
            x=0.037,
            c=0.225,
            expected=-1707.2154378902246,
        ),
        FormulaTestCase.value(
            params={"P": 14000.0, "d": 250.0, "A": 25000.0},
            x=0.037,
            c=0.225,
            expected=-1184.9991543651379,
        ),
        FormulaTestCase.value(
            params={"P": 12500.0, "d": 300.0, "A": 25000.0},
            x=0.037,
            c=0.225,
            expected=-913.0590235539113,
        ),
        FormulaTestCase.value(
            params={"P": 14000.0, "d": 250.0, "A": 25000.0},
            x=0.0,
            c=0.0,
            expected=-2000.0,
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedBradie2006Section21Page67Presentation(FormulaPresentation, formula=ModifiedBradie2006Section21Page67):
    """This class declares what a reader sees of `ModifiedBradie2006Section21Page67`."""

    param_presentations = (
        ParamPresentation("P", latex_symbol="P", meaning="The initial investment."),
        ParamPresentation("d", latex_symbol="d", meaning="The deposit at the end of each month."),
        ParamPresentation("A", latex_symbol="A", meaning="The target balance after 3 years."),
    )
    location_in_publication = "§2.1 (p. 67); Exercises 2.1-19, 2.5-20"
    definitions = ((r"\tmp{u}", r"\x - 0.1 \c"),)
    expression = (
        r"\begin{cases} \param{P} + 36 \param{d} - \param{A} & "
        r"\text{if } \tmp{u} = 0 \\ \operatorname{expm1}\left(36 "
        r"\operatorname{log1p}\left(\frac{\tmp{u}}{12}\right)\right) "
        r"\left(\param{P} + \frac{12 \param{d}}{\tmp{u}}\right) - "
        r"\left(\param{A} - \param{P}\right) & \text{otherwise} \end{cases}"
    )
    interval = "[0.01, 0.1]"
    summary = (
        "A savings balance minus a goal as a slightly convex function of the annual interest rate, with 1 simple "
        "root on the interval."
    )
    notes = (
        r"$\tmp{u}$ is the source's variable $r$, the annual interest rate.",
        (
            r"The expression equals the published function, $$\param{P} \left(1 + "
            r"\frac{\tmp{u}}{12}\right)^{36} + \param{d} \frac{\left(1 + "
            r"\tmp{u}/12\right)^{36} - 1}{\tmp{u}/12} - \param{A},$$ without rounding $1 + "
            r"\tmp{u}/12$ to float64 and without subtracting 1, which makes the published function "
            "exactly 0 at many x-values next to the root."
        ),
        (
            r"$\operatorname{expm1}(z)$ is $e^z - 1$, computed without cancellation for a small $z$, "
            r"and $\operatorname{log1p}(z)$ is $\ln(1 + z)$, computed without rounding $1 + z$."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=0.1)
