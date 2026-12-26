"""This module holds formula f1.99.3.6.28, the modified version of the published formula f1.3.6.28.

A change of formula f1.3.6.28 may need a matching change of this module.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedRootsFortran2025Case155(Formula):
    """This formula is the modified version of formula f1.3.6.28, from roots-fortran (2025).

    The source's function is ``(x^2 - x - 6.0)*(x^2 - 3.0*x + 2.0)``; the published interval is ``[2.5, 10]``.

    The published formula also has the intervals ``[0, 1.9]`` and ``[1.001, 2.001]``. This formula holds only the
    interval ``[2.5, 10]``: the test problem on ``[0, 1.9]`` satisfies the benchmark suite inclusion conditions, and
    the one on ``[1.001, 2.001]`` does not satisfy them, even when x is shifted so that the root on that interval, 2,
    becomes 0.

    The formula evaluates the published function at ``x + 3``, on the published interval shifted by -3, ``[-0.5, 7]``,
    so that the root, 3, becomes 0; ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the
    interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the conditions
    require bisection to spend a fixed number of evaluations, and bisection stops early where a midpoint lands on an
    exact 0 of f.

    The published function is exactly 0 only at a few floats next to the root, 3. An equivalent form on the published
    interval is still exactly 0 there, so bisection could still stop early.

    Floats lie closer together next to 0 than next to 3, so after the shift a midpoint rarely lands on a float at which
    f is exactly 0.

    The formula computes the shifted function as ``x*(x + 5)*(x + 2)*(x + 1)``, because adding 3 to x would round x,
    which makes f exactly 0 at many x-values next to the root.
    """

    number = (1, 99, 3, 6, 28)
    name = "Case 155"
    stable_id = "qdhrg73j"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``u + 3`` with ``u = x - c_scale*c``, as ``u*(u + 5)*(u + 2)*(u + 1)``.

        Category 1 states the rule for ``c_scale``.
        """
        x = x - 10.0 * c
        return x * (x + 5) * (x + 2) * (x + 1)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.5, 7.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.interval_bounds(params={}, expected=(-0.5, 7.0)),
        FormulaTestCase.value(params={}, x=1.75, c=0.125, expected=10.3125),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedRootsFortran2025Case155Presentation(FormulaPresentation, formula=ModifiedRootsFortran2025Case155):
    """This class declares what a reader sees of `ModifiedRootsFortran2025Case155`."""

    param_presentations = ()
    location_in_publication = "root_tests.f90, case 155–157"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u} (\tmp{u} + 5) (\tmp{u} + 2) (\tmp{u} + 1)"
    interval = "[-0.5, 7]"
    summary = "A quartic with 4 simple roots, of which only the largest, 0, lies on the interval."
    notes = (
        (
            r"The expression is the published function, $\left(\x^{2} - \x - 6\right) \left(\x^{2} - 3 \x + "
            r"2\right)$, evaluated at $\x + 3$, on the published interval $[2.5, 10]$ shifted by $-3$. The "
            "shift moves the root to 0, where floats lie closer together, so that bisection rarely lands on "
            "an x-value at which the function is exactly 0."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
