"""This module holds a formula of Chandrupatla (1997).

The formula comes from the row with the key ``2`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX


class Chandrupatla1997Function2(Formula):
    """This formula comes from Chandrupatla (1997).

    The survey writes the source's function as ``1 - 1/x^2``; the formula's intervals are `[0.5, 1.51]`; `[1E-4, 1E4]`;
    `[1E-6, 1E6]`; `[1E-10, 1E10]`; `[1E-12, 1E12]`.

    Printed zero: `x = 1`. The article says the author proposed it.

    The formula evaluates the published function at ``x*exp(-c*ln(b/a))`` on its interval: ``c`` scales x, so that the
    root moves by the factor ``(b/a)**c`` and never reaches 0. As ``c`` goes from 0 to 1, the root moves by the
    interval's full width in log scale.

    c-range calibration rejects a shift along x by ``c_scale*c`` on the intervals ``[1e-4, 1e4]`` and wider: there, the
    rounded interval width ``c_scale`` is ``1e4`` or more, so the shift takes ``a`` across the pole at 0 for every ``c``
    above ``1e-8``.
    """

    number = (1, 1, 7, 2)
    name = "Function 2"
    stable_id = "dx6xdbbo"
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
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b"),
                rows=(
                    (0.5, 1.51),
                    (0.0001, 10000.0),
                    (1e-06, 1000000.0),
                    (1e-10, 10000000000.0),
                    (1e-12, 1000000000000.0),
                ),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.5, "b": 1.51}, x=0.803, c=0.0, expected=-0.5508468399169365),
        FormulaTestCase.value(params={"a": 0.5, "b": 1.51}, x=0.803, c=0.25, expected=-1.6950844664052092),
        FormulaTestCase.value(params={"a": 0.0001, "b": 10000.0}, x=3000.0, c=0.0, expected=0.9999998888888889),
        FormulaTestCase.value(params={"a": 0.0001, "b": 10000.0}, x=6.30957, c=0.25, expected=-250.18891743125272),
        FormulaTestCase.value(params={"a": 1e-06, "b": 1000000.0}, x=300000.0, c=0.0, expected=0.9999999999888889),
        FormulaTestCase.value(params={"a": 1e-06, "b": 1000000.0}, x=15.8489, c=0.25, expected=-3980.087743782938),
        FormulaTestCase.value(params={"a": 1e-10, "b": 10000000000.0}, x=3000000000.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"a": 1e-10, "b": 10000000000.0}, x=100.0, c=0.25, expected=-999999.0000000003),
        FormulaTestCase.value(params={"a": 1e-12, "b": 1000000000000.0}, x=300000000000.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"a": 1e-12, "b": 1000000000000.0}, x=1000.0, c=0.25, expected=-999999.0),
        FormulaTestCase.interval_bounds(params={"a": 0.5, "b": 1.51}, expected=(0.5, 1.51)),
        FormulaTestCase.interval_bounds(params={"a": 0.0001, "b": 10000.0}, expected=(0.0001, 10000.0)),
        FormulaTestCase.interval_bounds(params={"a": 1e-06, "b": 1000000.0}, expected=(1e-06, 1000000.0)),
        FormulaTestCase.interval_bounds(params={"a": 1e-10, "b": 10000000000.0}, expected=(1e-10, 10000000000.0)),
        FormulaTestCase.interval_bounds(params={"a": 1e-12, "b": 1000000000000.0}, expected=(1e-12, 1000000000000.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Chandrupatla1997Function2Presentation(FormulaPresentation, formula=Chandrupatla1997Function2):
    """This class declares what a reader sees of `Chandrupatla1997Function2`."""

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
        r"0.01 of 1 for $\x$ above 10 times that root."
    )
    notes = (
        (
            r"$\c$ scales x, so that the root moves by the factor $(\param{b}/\param{a})^{\c}$ and never reaches 0. "
            r"A shift along x would move the lower bound of the intervals $[10^{-4}, 10^{4}]$ and wider across the "
            r"pole at 0, because the shift per unit of $\c$, the interval's width rounded to a power of 10, is many "
            "orders of magnitude larger than the lower bound's distance from 0."
        ),
    )
    effect_of_c = ScalesX()
