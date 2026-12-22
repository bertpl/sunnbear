"""This module holds formula f1.99.1.13.22, the modified version of the published formula f1.1.13.22.

A change of formula f1.1.13.22 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedGanchovskiEtAl2026FunctionF81(Formula):
    """This formula is the modified version of formula f1.1.13.22, from Ganchovski et al. (2026).

    The source's function, with its misprint corrected, is ``if(x > -1; 1 + sin(1/(x + 1)); -1)``; the published
    interval is ``[-1, 1]``.

    `Test Functions.pdf` prints the first branch as `1 + sin(1/(x + 1)) - 1` and the second as `0`, with no closing
    brace after the case brace. That layout is a misprint of `if(x > -1; 1 + sin(1/(x + 1)); 0) - 1`, Oliveira &
    Takahashi's function, which the authors' Calcpad worksheet `Root finding tests.cpd` defines (commit `0d6efd5` of
    https://github.com/Just-A-Random-Geek/ModAB-Root-Finding); as printed, the function is 0 at the left end `x = -1`,
    where a bracketing method on `[-1, 1]` stops in place of the printed root -0.682.

    The formula's interval starts at ``-1.02``, left of the jump at -1 by 1% of the published interval's width, rounded
    half up to 1 significant digit; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the
    new interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the jump lies at
    ``a = -1``: with any ``c < 0``, ``f(a)`` takes the branch ``1 + sin(1/(x + 1))``, which is never negative, so that
    ``f`` no longer changes sign on the interval.
    """

    number = (1, 99, 1, 13, 22)
    name = "Function f81"
    stable_id = "krka0ng6"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        if x > -1:
            return 1 + math.sin(1 / (x + 1))
        else:
            return -1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.02, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.414, c=0.505, expected=0.7810954965230892),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.02, 1.0)),
        FormulaTestCase.value(params={}, x=-1.01, c=0.0, expected=-1.0),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedGanchovskiEtAl2026FunctionF81Presentation(
    FormulaPresentation, formula=ModifiedGanchovskiEtAl2026FunctionF81
):
    """This class declares what a reader sees of `ModifiedGanchovskiEtAl2026FunctionF81`."""

    param_presentations = ()
    location_in_publication = "Table 2, f81"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} 1 + \sin{\left(\frac{1}{\tmp{u} + 1} \right)} & \text{for}\: \tmp{u} > -1 "
        r"\\-1 & \text{otherwise} \end{cases}"
    )
    interval = "[-1.02, 1]"
    summary = (
        r"A function negative only up to $\x = \c - 1$ and, above that point, oscillating ever faster toward "
        r'it and touching 0 infinitely often, referred to in the source as "Warsaw".'
    )
    notes = (
        (
            "The interval starts at $-1.02$, not at the published $-1$, where the function jumps from "
            r"$-1$ to a branch that is never negative: for any $\c < 0$, the shift along x puts the "
            "published lower bound on that branch, so that the published interval holds no sign "
            "change."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
