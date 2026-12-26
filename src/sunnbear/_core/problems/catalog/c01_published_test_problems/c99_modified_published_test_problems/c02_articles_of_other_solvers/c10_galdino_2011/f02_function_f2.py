"""This module holds formula f1.99.2.10.2, the modified version of the published formula f1.2.10.2.

A change of formula f1.2.10.2 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedGaldino2011FunctionF2(Formula):
    """This formula is the modified version of formula f1.2.10.2, from Galdino (2011).

    The source's function is ``(x - 4)^5*log(x)``; the published interval is ``[3.5, 4.5]``.

    The formula evaluates the published function at ``x + 4``, on the published interval shifted by -4, ``[-0.5,
    0.5]``, so that the root, 4, becomes 0; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded
    width of the interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions
    require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an
    exact 0 of f.

    The published function is exactly 0 only at a few floats next to the root, 4. An equivalent form on the published
    interval is still exactly 0 there, so bisection could still stop early.

    Floats lie closer together next to 0 than next to 4, so after the shift a midpoint rarely lands on a float at which
    f is exactly 0.

    The formula computes the shifted function as ``x**5 * log(x + 4)``, because computing the 5th power as ``((x + 4) -
    4)**5`` would round x, which makes f exactly 0 at many x-values next to the root. The rounding of ``x + 4`` inside
    the logarithm adds no exact 0, because the logarithm is not 0 near the root.
    """

    number = (1, 99, 2, 10, 2)
    name = "Function f2"
    stable_id = "psrmaij6"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``u + 4`` with ``u = x - c_scale*c``, as ``u**5 * log(u + 4)``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 1.0 * c
        return x**5 * math.log(x + 4)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.5, 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(-0.5, 0.5)),
        FormulaTestCase.value(params={}, x=0.375, c=-0.125, expected=0.04700241864925857),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedGaldino2011FunctionF2Presentation(FormulaPresentation, formula=ModifiedGaldino2011FunctionF2):
    """This class declares what a reader sees of `ModifiedGaldino2011FunctionF2`."""

    param_presentations = ()
    location_in_publication = "Table IV, f2"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{5} \ln(\tmp{u} + 4)"
    interval = "[-0.5, 0.5]"
    summary = (
        r"A 5th power times a slowly varying logarithm, with a root of multiplicity 5 and values below $1.5 \cdot "
        "10^{-5}$ in magnitude within 0.1 of that root."
    )
    notes = (
        (
            r"The expression is the published function, $(\x - 4)^{5} \ln(\x)$, evaluated at $\x + 4$, on the "
            "published interval $[3.5, 4.5]$ shifted by $-4$. The shift moves the root to 0, where floats lie "
            "closer together, so that bisection rarely lands on an x-value at which the function is exactly "
            "0."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
