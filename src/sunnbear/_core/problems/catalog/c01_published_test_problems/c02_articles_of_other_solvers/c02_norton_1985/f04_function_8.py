"""This module holds a formula of Norton (1985).

The formula comes from the row with the key ``8`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Norton1985Function8(Formula):
    """This formula comes from Norton (1985).

    The survey writes the source's function as ``x^n + a*x + b``, with the parameters `a = 1, b = 0`; `n = 3, 5, 9, 19`;
    the formula's interval is ``[-0.7, 1]``.

    Group II: a simple zero, and an inflection point of order `n - 1` or `n` at or near it. The root is exactly 0; the
    article notes that Bus–Dekker's Algorithm R needs 362 evaluations for `x^3 + x` at `eps = 2^-62`, `eta = 2^-129`.
    """

    number = (1, 2, 2, 4)
    name = "Function 8"
    stable_id = "om9d0rxk"
    param_names = ("w1", "w2", "n")

    @staticmethod
    def parametrized_fun(x: float, c: float, w1: float, w2: float, n: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**n + w1 * x + w2

    def interval_bounds(self, w1: float, w2: float, n: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.7, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("w1", "w2", "n"),
                rows=((1.0, 0.0, 3.0), (1.0, 0.0, 5.0), (1.0, 0.0, 9.0), (1.0, 0.0, 19.0)),
                summary="The published parameter values.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"w1": 1.0, "w2": 0.0, "n": 3.0}, x=-0.19, c=0.0, expected=-0.196859),
        FormulaTestCase.value(params={"w1": 1.0, "w2": 0.0, "n": 3.0}, x=-0.19, c=0.425, expected=-0.847608375),
        FormulaTestCase.value(params={"w1": 1.0, "w2": 0.0, "n": 5.0}, x=-0.19, c=0.0, expected=-0.1902476099),
        FormulaTestCase.value(params={"w1": 1.0, "w2": 0.0, "n": 9.0}, x=-0.19, c=0.0, expected=-0.1900003226876978),
        FormulaTestCase.value(params={"w1": 1.0, "w2": 0.0, "n": 19.0}, x=-0.19, c=0.0, expected=-0.1900000000000198),
        FormulaTestCase.interval_bounds(params={"w1": 1.0, "w2": 0.0, "n": 3.0}, expected=(-0.7, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Norton1985Function8Presentation(FormulaPresentation, formula=Norton1985Function8):
    """This class declares what a reader sees of `Norton1985Function8`."""

    param_presentations = (
        ParamPresentation("w1", latex_symbol="w_1", meaning=r"The coefficient of $\tmp{u}$."),
        ParamPresentation("w2", latex_symbol="w_2", meaning="The constant term."),
        ParamPresentation("n", latex_symbol="n"),
    )
    location_in_publication = "Section 4, function 8"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{\param{n}} + \param{w1} \tmp{u} + \param{w2}"
    interval = "[-0.7, 1]"
    summary = (
        r"An increasing function whose 1 simple root is an inflection point where the derivatives of order 2 to "
        r"$\param{n} - 1$ are all 0."
    )
    notes = (r"$\param{w1}$ and $\param{w2}$ are the source's parameters $a$ and $b$.",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
