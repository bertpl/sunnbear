"""This module holds formula f1.99.3.2.6, the modified version of the published formula f1.3.2.6.

A change of formula f1.3.2.6 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ScalesX


class ModifiedBurkardt2016ProblemP06(Formula):
    """This formula is the modified version of formula f1.3.2.6, from Burkardt (2016).

    The survey writes the source's function as ``exp(x) - 2.0 - 1.0/(10.0*x)^2 + 2.0/(100.0*x)^3``; the published
    intervals are `[0.00001, 20.0]` (rang); `[0.0002, 2.0]` (starts 1 and 2).

    The source's starting points, in order, are `0.0002` and `2.0`. The title has `- 2 / ( 100 * X )^3` where the code
    and the docstring have `+`. The function does not change sign on `rang`, `[0.00001, 20.0]`, which holds 2 roots,
    about `0.0001999992` and `0.7032048404`; `p06_root` returns only the 2nd, `0.7032048403631358`.

    The formula holds only the test problem on ``[1e-05, 20]``. The formula changes that interval to ``[0.08, 20]``: its
    lower bound moves right of the first root, near 0.00019, so that the interval holds 1 of the 2 roots.

    Like the published formula, it evaluates the function at ``u = x*exp(-c*ln(b/a))`` on its interval ``[a, b]``:
    ``c`` scales x, so that the root moves by the factor ``(b/a)**c`` and never reaches 0.

    The formula returns 0 where ``|u|`` is below ``1e-100``, a band around the pole of order 3 at ``u = 0`` that holds
    every point at which the published function divides by 0 or overflows; everywhere else the formula equals the
    published function at ``u``.

    The published test problem on ``[1e-05, 20]`` does not satisfy the benchmark suite inclusion conditions, because
    the published interval holds 2 roots, an even number, so that ``f(a)`` and ``f(b)`` have the same sign.
    """

    number = (1, 99, 3, 2, 6)
    name = "Problem p06"
    stable_id = "g1i1w45c"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate f at ``x*exp(-c*ln(b/a))`` on the interval ``[a, b] = [0.08, 20]``, with 0 around the pole."""
        x = x * math.exp(-c * math.log(20.0 / 0.08))
        # The term 2/(100*x)**3 overflows for |x| below about 2e-105, and divides by 0 for |x| below about 1.7e-110,
        # where (100*x)**3 underflows to 0; the guard's threshold 1e-100 lies above both.
        if abs(x) < 1e-100:
            return 0.0
        else:
            return math.exp(x) - 2.0 - 1.0 / (10.0 * x) ** 2 + 2.0 / (100.0 * x) ** 3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.08, 20.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=6.056, c=0.4975, expected=-0.5917466052536123),
        FormulaTestCase.value(params={}, x=5.0, c=0.5, expected=-0.727994052479877),
        FormulaTestCase.value(params={}, x=0.5, c=-0.25, expected=5.299678824804001),
        FormulaTestCase.value(params={}, x=1e-105, c=0.0, expected=0.0),
        FormulaTestCase.interval_bounds(params={}, expected=(0.08, 20.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedBurkardt2016ProblemP06Presentation(FormulaPresentation, formula=ModifiedBurkardt2016ProblemP06):
    """This class declares what a reader sees of `ModifiedBurkardt2016ProblemP06`."""

    param_presentations = ()
    location_in_publication = "Problem p06"
    definitions = ((r"\tmp{u}", r"\x e^{-\c \ln(250)}"),)
    expression = (
        r"\begin{cases} "
        r"0 & \text{if } |\tmp{u}| < 10^{-100} \\ "
        r"e^{\tmp{u}} - 2 - \frac{1}{\left(10 \tmp{u}\right)^{2}} + \frac{2}{\left(100 \tmp{u}\right)^{3}} "
        r"& \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[0.08, 20]"
    summary = (
        r"A function with a simple root and, below that root, a narrow dip to about $-3.7 \cdot 10^{4}$, a second "
        r"root, and a pole of order 3 at $\x = 0$."
    )
    notes = (
        (
            "The interval starts at 0.08, not at the published $10^{-5}$, so that it holds 1 of the "
            "published interval's 2 roots: with an even number of roots, the function has the same "
            "sign at both published bounds."
        ),
        (
            r"$\c$ scales x, as in the published formula, so that the root moves by the factor $250^{\c}$ and never "
            "reaches 0."
        ),
        (
            r"The expression is 0 for $|\tmp{u}| < 10^{-100}$, a band around the pole at $\tmp{u} = 0$ that holds "
            "every point at which the published function divides by 0 or overflows in float64."
        ),
    )
    effect_of_c = ScalesX()
