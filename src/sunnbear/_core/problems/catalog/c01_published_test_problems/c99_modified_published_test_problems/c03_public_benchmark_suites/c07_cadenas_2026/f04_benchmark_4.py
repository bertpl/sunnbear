"""This module holds formula f1.99.3.7.4, the modified version of the published formula f1.3.7.4.

A change of formula f1.3.7.4 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedCadenas2026Benchmark4(Formula):
    """This formula is the modified version of formula f1.3.7.4, from Cadenas (2026).

    The source's function is ``1/(x - 3.5) + 2``; the published interval is ``[2.9, 3.1]``.

    The formula evaluates the published function at ``x + 3``, on the published interval shifted by -3, ``[-0.1,
    0.1]``, so that the root, 3, becomes 0; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded
    width of the interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions
    require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an
    exact 0 of f.

    The published function is exactly 0 only at a few floats next to the root, 3. An equivalent form on the published
    interval is still exactly 0 there, so bisection could still stop early.

    Floats lie closer together next to 0 than next to 3, so after the shift a midpoint rarely lands on a float at which
    f is exactly 0.

    The formula computes the shifted function as ``2*x/(x - 0.5)``, because adding 3 to x would round x, which makes f
    exactly 0 at many x-values next to the root.
    """

    number = (1, 99, 3, 7, 4)
    name = "Benchmark 4"
    stable_id = "m79qj8gn"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``u + 3`` with ``u = x - c_scale*c``, as ``2*u/(u - 0.5)``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 0.1 * c
        return 2 * x / (x - 0.5)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.1, 0.1)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(-0.1, 0.1)),
        FormulaTestCase.value(params={}, x=0.0625, c=0.5, expected=-0.05128205128205127),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedCadenas2026Benchmark4Presentation(FormulaPresentation, formula=ModifiedCadenas2026Benchmark4):
    """This class declares what a reader sees of `ModifiedCadenas2026Benchmark4`."""

    param_presentations = ()
    location_in_publication = "table1.py, benchmark 4"
    definitions = ((r"\tmp{u}", r"\x - 0.1 \c"),)
    expression = r"\frac{2 \tmp{u}}{\tmp{u} - 0.5}"
    interval = "[-0.1, 0.1]"
    summary = "A hyperbola with 1 simple root, decreasing on the interval, with its pole 0.4 above the upper bound."
    notes = (
        (
            r"The expression is the published function, $\frac{1}{\x - 3.5} + 2$, evaluated at $\x + 3$, on "
            "the published interval $[2.9, 3.1]$ shifted by $-3$. The shift moves the root to 0, where floats "
            "lie closer together, so that bisection rarely lands on an x-value at which the function is "
            "exactly 0."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=0.1)
