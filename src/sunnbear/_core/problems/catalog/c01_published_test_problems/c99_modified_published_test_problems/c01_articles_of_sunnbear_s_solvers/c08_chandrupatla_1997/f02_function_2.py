"""This module holds formula f1.99.1.8.2, the modified version of the published formula f1.1.8.2.

A change of formula f1.1.8.2 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX


class ModifiedChandrupatla1997Function2(Formula):
    """This formula is the modified version of formula f1.1.8.2, from Chandrupatla (1997).

    The survey writes the source's function as ``1 - 1/x^2``; the published intervals are `[0.5, 1.51]`; `[1E-4, 1E4]`;
    `[1E-6, 1E6]`; `[1E-10, 1E10]`; `[1E-12, 1E12]`.

    Printed zero: `x = 1`. The article says the author proposed it.

    The formula holds only the test problem on the widest published interval, ``[1e-12, 1e12]``, which becomes
    ``[1e-12, 1e10]``. Like the published formula, it evaluates the published function at ``x*exp(-c*ln(b/a))`` on its
    interval: ``c`` scales x, so that the root moves by the factor ``(b/a)**c`` and never reaches 0.

    The published test problem on ``[1e-12, 1e12]`` does not satisfy the benchmark suite inclusion conditions. On that
    interval, `xtol` scales with the interval's width and is about 2. The root lies at ``(b/a)**c``, which is 1 at
    ``c = 0``, so at the smallest values of ``c`` the root lies within `xtol` of ``a``.

    snuffled's diagnostics report that all roots lie too close to the interval's edge when they lie within a few times
    `xtol` of a bound, and the validation stage then rejects the test problem with
    `snuffled_all_roots_too_close_to_edge`.

    ``1e10`` is the largest power of 10 for ``b`` at which the root stays more than a few times `xtol` from ``a``.
    """

    number = (1, 99, 1, 8, 2)
    name = "Function 2"
    stable_id = "jfas88de"
    param_names = ("a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float) -> float:
        """Evaluate the published function at ``x*exp(-c*ln(b/a))``."""
        x = x * math.exp(-c * math.log(b / a))
        return 1 - 1 / x**2

    def interval_bounds(self, a: float, b: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the parameter values of the modified test problems."""
        return (
            ParamTable(
                names=("a", "b"),
                rows=((1e-12, 10000000000.0),),
                summary="The widest published interval, $[10^{-12}, 10^{12}]$, narrowed to $[10^{-12}, 10^{10}]$.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 1e-12, "b": 10000000000.0}, x=251.189, c=0.25, expected=-1584887.6893402336),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedChandrupatla1997Function2Presentation(FormulaPresentation, formula=ModifiedChandrupatla1997Function2):
    """This class declares what a reader sees of `ModifiedChandrupatla1997Function2`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
    )
    location_in_publication = "Table 1, function 2"
    definitions = ((r"\tmp{u}", r"\x e^{-\c \ln(\param{b}/\param{a})}"),)
    expression = r"1 - \frac{1}{\tmp{u}^{2}}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"An increasing function with 1 root, steep near the lower bound because of a pole at $\x = 0$, and within "
        r"0.01 of 1 above 10 times that root."
    )
    notes = (
        (
            r"$\c$ scales x, as in the published formula, so that the root moves by the factor "
            r"$(\param{b}/\param{a})^{\c}$ and never reaches 0."
        ),
        (
            "The widest published interval, $[10^{-12}, 10^{12}]$, becomes $[10^{-12}, 10^{10}]$, "
            "because the benchmark's tolerance on x is a fixed fraction of the interval's width."
        ),
        (
            "On the published interval that tolerance is about 2, so that at the smallest values of "
            r"$\c$ the root, near 1, lies within that tolerance of the lower bound, closer than the "
            "benchmark suite inclusion conditions allow."
        ),
    )
    effect_of_c = ScalesX()
