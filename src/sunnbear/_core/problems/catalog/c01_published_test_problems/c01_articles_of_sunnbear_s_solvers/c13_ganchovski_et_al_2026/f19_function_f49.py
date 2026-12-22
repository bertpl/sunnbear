"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f49`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import real_root


class GanchovskiEtAl2026FunctionF49(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``if(x <= 0; -x^3 - x - 1; x^(1/3) - x - 1)``; the formula's interval is
    ``[-1, 1]``.

    The formula follows the article and `Test Functions.pdf`, which print `x^(1/3)`; the plot in `Test Functions.pdf`
    shows the cube-root branch. The C# code writes the exponent `1/3` as an integer division, which is 0, so it computes
    `x^0 - x - 1` for `x > 0`, as does sunnbear's test transcription in
    `tests/solvers/paper_problems/ganchovski_et_al.py`.
    """

    number = (1, 1, 13, 19)
    name = "Function f49"
    stable_id = "ryeh9icv"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        if x <= 0:
            return -(x**3) - x - 1
        else:
            return real_root(x, 3) - x - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=-0.5359999999999999),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=0.6290000000000001),
        FormulaTestCase.value(params={}, x=1.0, c=0.0, expected=-1.0),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF49Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF49):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF49`."""

    param_presentations = ()
    location_in_publication = "Table 2, f49"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\begin{cases} - \tmp{u}^{3} - \tmp{u} - 1 & \text{for}\: \tmp{u} \leq 0 "
        r"\\\sqrt[3]{\tmp{u}} - \tmp{u} - 1 & \text{otherwise} \end{cases}"
    )
    interval = "[-1, 1]"
    summary = (
        r"A cubic piece holding the 1 root, joined continuously at $\x = \c$ to a cube-root piece that starts "
        r"with an infinite slope and stays below $-0.6$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
