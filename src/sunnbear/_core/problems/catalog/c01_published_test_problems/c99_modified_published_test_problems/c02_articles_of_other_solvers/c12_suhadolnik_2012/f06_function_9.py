"""This module holds formula f1.99.2.12.6, the modified version of the published formula f1.2.12.6.

A change of formula f1.2.12.6 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedSuhadolnik2012Function9(Formula):
    """This formula is the modified version of formula f1.2.12.6, from Suhadolnik (2012).

    The source's function is ``(x - 1)^3 - 1``; the published interval is ``[1.5, 3]``.

    The formula evaluates the published function at ``x + 2``, on the published interval shifted by -2, ``[-0.5, 1]``,
    so that the root, 2, becomes 0; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the
    interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions
    require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an
    exact 0 of f.

    The published function is exactly 0 only at a few floats next to the root, 2. An equivalent form on the published
    interval is still exactly 0 there, so bisection could still stop early.

    Floats lie closer together next to 0 than next to 2, so after the shift a midpoint rarely lands on a float at which
    f is exactly 0.

    The formula computes the shifted function as ``x*(x**2 + 3*x + 3)``, because adding 2 to x would round x, which
    makes f exactly 0 at many x-values next to the root.
    """

    number = (1, 99, 2, 12, 6)
    name = "Function 9"
    stable_id = "n3e7m1sr"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``u + 2`` with ``u = x - c_scale*c``, as ``u*(u**2 + 3*u + 3)``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 1.0 * c
        return x * (x**2 + 3 * x + 3)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.5, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(-0.5, 1.0)),
        FormulaTestCase.value(params={}, x=0.25, c=0.375, expected=-0.330078125),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedSuhadolnik2012Function9Presentation(FormulaPresentation, formula=ModifiedSuhadolnik2012Function9):
    """This class declares what a reader sees of `ModifiedSuhadolnik2012Function9`."""

    param_presentations = ()
    location_in_publication = "Table 1, function 9"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u} \left(\tmp{u}^{2} + 3 \tmp{u} + 3\right)"
    interval = "[-0.5, 1]"
    summary = "A cubic with 1 simple root, and with an inflection point of slope 0 at a distance of 1 below that root."
    notes = (
        (
            r"The expression is the published function, $(\x - 1)^{3} - 1$, evaluated at $\x + 2$, on the "
            "published interval $[1.5, 3]$ shifted by $-2$. The shift moves the root to 0, where floats lie "
            "closer together, so that bisection rarely lands on an x-value at which the function is exactly "
            "0."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
