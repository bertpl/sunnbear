"""This module holds formula f1.99.1.12.3, the modified version of the published formula f1.1.12.3.

A change of formula f1.1.12.3 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedGanchovskiEtAl2026FunctionF42(Formula):
    """This formula is the modified version of formula f1.1.12.3, from Ganchovski et al. (2026).

    The source's function is ``(x^2 - x - 6)*(x^2 - 3*x + 2)``; the published interval is ``[0, pi]``.

    The published formula also has the interval ``[0, 4]``, whose test problem satisfies the benchmark suite inclusion
    conditions, so this formula holds only the interval ``[0, pi]``. The value ``pi`` is rounded to 12 significant
    digits, as in the published formula.

    The formula evaluates the published function at ``x + 2``, on the published interval shifted by -2, ``[-2, pi -
    2]``, so that 2, the middle one of the 3 roots on the published interval, becomes 0; ``c`` shifts x by the rule of
    category 1, with ``c_scale`` the rounded width of the interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions
    require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an
    exact 0 of f.

    The published function is exactly 0 only at a few floats next to each root. An equivalent form on the published
    interval is still exactly 0 there, so bisection could still stop early.

    Bisection never converges to the middle root: it always keeps an interval with f negative at the lower bound and
    positive at the upper bound, while f changes from positive to negative at the middle root.

    The shift helps because it moves the root 3 to 1, where floats lie closer together, so that a midpoint lands on an
    exact 0 less often.

    The formula computes the shifted function as ``(x - 1)*(x + 4)*(x + 1)*x``, because adding 2 to x would round x,
    which makes f exactly 0 at many x-values next to 0.
    """

    number = (1, 99, 1, 12, 3)
    name = "Function f42"
    stable_id = "z63zeue3"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``u + 2`` with ``u = x - c_scale*c``, as ``(u - 1)*(u + 4)*(u + 1)*u``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 1.0 * c
        return (x - 1) * (x + 4) * (x + 1) * x

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-2.0, 1.14159265359)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(-2.0, 1.14159265359)),
        FormulaTestCase.value(params={}, x=0.375, c=0.625, expected=0.87890625),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedGanchovskiEtAl2026FunctionF42Presentation(
    FormulaPresentation, formula=ModifiedGanchovskiEtAl2026FunctionF42
):
    """This class declares what a reader sees of `ModifiedGanchovskiEtAl2026FunctionF42`."""

    param_presentations = ()
    location_in_publication = "Table 2, f42"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"(\tmp{u} - 1) (\tmp{u} + 4) (\tmp{u} + 1) \tmp{u}"
    interval = "[-2, 1.14159265359]"
    summary = "A quartic with 3 simple roots on the interval, at -1, 0 and 1, and a 4th root below the interval."
    notes = (
        (
            r"The expression is the published function, $\left(\x^{2} - \x - 6\right) \left(\x^{2} - 3 \x + "
            r"2\right)$, evaluated at $\x + 2$, on the published interval $[0, 3.14159265359]$ shifted by "
            "$-2$. The shift moves the largest root from 3 to 1, where floats lie closer together, so that "
            "bisection lands less often on an x-value at which the function is exactly 0."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
