"""This module holds formula f1.99.3.2.5, the modified version of the published formula f1.3.2.5.

A change of formula f1.3.2.5 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedGsl2024FunctionFunc6(Formula):
    """This formula is the modified version of formula f1.3.2.5, from GSL (2024).

    The survey writes the source's function as ``(x - 1)^7``; the published interval is ``[0.9995, 1.0002]``.

    Starting point 0.9, run by `steffenson` only; derivative given

    The formula evaluates ``x**7``, the published function at ``x + 1``, on the published interval shifted by -1,
    ``[-0.0005, 0.0002]``, which lies around 0; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded
    width of the new interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because its interval is
    narrow around the root at 1: the ratio of the interval's largest bound to its width, about 1429, is above the
    conditions' limit of 100.

    The published function evaluated at ``x + 1`` does not satisfy the conditions either, because they require
    bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an exact 0
    of f. Adding 1 to x rounds x to the spacing of the floats near 1, about 2.2e-16, so that f is exactly 0 where
    ``abs(x)`` is below about 1.1e-16; ``x**7`` adds nothing to x, so it does not round x.
    """

    number = (1, 99, 3, 2, 5)
    name = "Function func6"
    stable_id = "e12t7h1u"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c + 1``, as ``(x - c_scale*c)**7``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 0.001 * c
        return x**7

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.0005, 0.0002)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    # a case with `atol=0.0` has an expected value so small that the default `atol`
    # would accept any value near 0, 0 among them
    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(-0.0005, 0.0002)),
        FormulaTestCase.value(params={}, x=-0.00029, c=0.175, expected=-4.700788051621643e-24, atol=0.0),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedGsl2024FunctionFunc6Presentation(FormulaPresentation, formula=ModifiedGsl2024FunctionFunc6):
    """This class declares what a reader sees of `ModifiedGsl2024FunctionFunc6`."""

    param_presentations = ()
    location_in_publication = "test_funcs.c, func6"
    definitions = ((r"\tmp{u}", r"\x - 0.001 \c"),)
    expression = r"\tmp{u}^{7}"
    interval = "[-0.0005, 0.0002]"
    summary = (
        "A 7th power on an interval so narrow that the function stays below $10^{-22}$ in magnitude over the whole "
        "interval."
    )
    notes = (
        (
            r"The expression is the published function, $(\x - 1)^7$, evaluated at $\x + 1$, on the "
            "published interval $[0.9995, 1.0002]$ shifted by $-1$, because the published interval's "
            "largest bound is about 1429 times its width, more than the benchmark suite inclusion "
            "conditions allow."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=0.001)
