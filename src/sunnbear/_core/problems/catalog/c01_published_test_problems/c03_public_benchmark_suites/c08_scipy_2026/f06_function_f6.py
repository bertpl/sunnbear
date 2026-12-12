"""This module holds a formula of SciPy (2026).

The formula comes from the row with the key ``f6`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import uniform_noise


class Scipy2026FunctionF6(Formula):
    """This formula comes from SciPy (2026).

    The survey writes the source's function as ``random()`` (x > 1); ``-random()`` (x < 1); ``0`` (x = 1); the formula's
    interval is ``[0.5, sqrt(3)]``.

    A formula is a pure function of x, so ``random()`` is ``uniform_noise(x)``, a value in ``[0, 1)`` that depends only
    on x and is distributed as a uniform random draw. The source's cache also returns the same value for a repeat call
    at the same x.

    ID original.05.00, the same ID as ``f5``; smoothness -inf; ``random()`` is Python's uniform draw from ``[0, 1)``; no
    derivatives; the module's ``description`` string says that f6 is positive to the left of 1 and negative to the
    right, the reverse of the code
    """

    number = (1, 3, 8, 6)
    name = "Function f6"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        if x > 1.0:
            return uniform_noise(x)
        elif x < 1.0:
            return -uniform_noise(x)
        else:
            return 0.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.5, 1.7320508075688772)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.869615, c=0.0, expected=-0.0187790697131488),
        FormulaTestCase.value(params={}, x=0.869615, c=0.3075, expected=-0.7763593006037288),
        FormulaTestCase.value(params={}, x=1.5, c=0.0, expected=0.8392744991175021),
        FormulaTestCase.value(params={}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.interval_bounds(params={}, expected=(0.5, 1.7320508075688772)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Scipy2026FunctionF6Presentation(FormulaPresentation, formula=Scipy2026FunctionF6):
    """This class declares what a reader sees of `Scipy2026FunctionF6`."""

    param_presentations = ()
    location_in_publication = "Collection “original”, f6"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"U(\tmp{u}) & \text{if } \tmp{u} > 1 \\ "
        r"-U(\tmp{u}) & \text{if } \tmp{u} < 1 \\ "
        r"0 & \text{otherwise} "
        r"\end{cases}"
    )
    interval = r"[0.5, \sqrt{3}]"
    summary = (
        "A function of pseudo-random values, negative below the root and positive above it, whose magnitude does "
        "not depend on the distance to the root."
    )
    notes = (
        r"$U(\tmp{u})$ is a pseudo-random value in $[0, 1)$ that depends only on $\tmp{u}$ and is distributed "
        r"uniformly: evaluations at the same $\tmp{u}$ give the same value, and evaluations at different values "
        r"of $\tmp{u}$ give independent values.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
