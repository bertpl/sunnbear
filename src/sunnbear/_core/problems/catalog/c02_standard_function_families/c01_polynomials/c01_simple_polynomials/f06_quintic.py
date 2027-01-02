"""This formula is the quintic ``x + w2*(x^2 - 1) + w3*(x^3 - x) + w4*(x^4 - x^2) + w5*(x^5 - x^3) + c``."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamAxis, ParamProductGrid, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Quintic(Formula):
    """`Quintic` is ``x + w2*(x^2 - 1) + w3*(x^3 - x) + w4*(x^4 - x^2) + w5*(x^5 - x^3) + c`` on ``[-1, 1]``.

    Each of the 4 parameters is the weight of a polynomial that is 0 at both bounds, so at ``c = 0`` the function
    passes through ``(-1, -1)`` and ``(1, 1)`` for every parameter tuple. The digit in each parameter's name is the
    degree of that parameter's polynomial:

    - ``w2`` is the weight of ``x^2 - 1``, so the function's value at ``x = 0`` is ``-w2`` at ``c = 0``;
    - ``w3`` is the weight of ``x^3 - x``, whose slope at ``x = 0`` is -1, so the function's slope there is
      ``1 - w3``: above ``w3 = 1`` the slope turns negative, and the function can have 3 roots;
    - ``w4`` and ``w5`` are the weights of ``x^4 - x^2`` and ``x^5 - x^3``, which are 0 at ``x = 0`` with a slope of 0
      there, so ``w4`` and ``w5`` change the function's shape on both halves of the interval without moving the
      function's value or slope at 0; only a nonzero ``w5`` makes the function a quintic, which can have 5 roots.

    At ``w4 = w5 = 0`` the function is a cubic, and other formulas of the category cover 2 special cases of that
    cubic:

    - ``w3 = w4 = w5 = 0`` is `LinearPlusEvenPower` at ``p = 2`` and ``w = w2``;
    - ``w2 = w4 = w5 = 0`` is `LinearPlusOddPower` at ``p = 3`` and ``m = 1 - w3``.

    ``(w2, w3, w4, w5)`` and ``(-w2, w3, -w4, w5)`` give mirror images of each other (``x`` to ``-x``, ``f`` to
    ``-f``, ``c`` to ``-c``), so the recipe holds only ``w2 >= 0``.

    ``c`` adds to the function value, so the values at the bounds are ``-1 + c`` and ``1 + c`` for every parameter
    tuple.
    """

    number = (2, 1, 1, 6)
    name = "Quintic"
    stable_id = "ob5rcyvq"
    param_names = ("w2", "w3", "w4", "w5")

    @staticmethod
    def parametrized_fun(x: float, c: float, w2: float, w3: float, w4: float, w5: float) -> float:
        """Evaluate ``x + w2*(x^2 - 1) + w3*(x^3 - x) + w4*(x^4 - x^2) + w5*(x^5 - x^3) + c``."""
        return x + (x * x - 1.0) * (w2 + x * (w3 + x * (w4 + w5 * x))) + c

    def interval_bounds(self, w2: float, w3: float, w4: float, w5: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``, which every parameter tuple shares."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that draws a spread subset of the grid of ``w2``, ``w3``, ``w4`` and ``w5``.

        The ranges are wide, so that the grid holds functions that differ greatly from the line ``x``, among them
        functions whose value at ``x = 0`` lies far from 0.

        The subset holds enough quadruples that neighboring candidates already behave much alike, so a larger subset
        would add little.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("w2", 0.0, 10.0, 0.2),
                    ParamAxis("w3", -10.0, 10.0, 0.2),
                    ParamAxis("w4", -10.0, 10.0, 0.2),
                    ParamAxis("w5", -10.0, 10.0, 0.2),
                ),
                n_tuples=150,
                summary=(
                    "Functions that all differ clearly from a straight line, most of them with 1 root. Their "
                    "difficulty varies little."
                ),
            ),
        )

    test_cases = (
        # 0.5 + (0.25 - 1)*(1 + 0.5*(1 + 0.5*(1 + 0.5)))
        FormulaTestCase.value(params={"w2": 1.0, "w3": 1.0, "w4": 1.0, "w5": 1.0}, x=0.5, c=0.0, expected=-0.90625),
        FormulaTestCase.value(  # c shifts the value
            params={"w2": 1.0, "w3": 1.0, "w4": 1.0, "w5": 1.0}, x=0.5, c=0.25, expected=-0.65625
        ),
        FormulaTestCase.value(  # the value at x = 0 is -w2
            params={"w2": 1.5, "w3": -2.0, "w4": 3.0, "w5": -4.0}, x=0.0, c=0.0, expected=-1.5
        ),
        FormulaTestCase.value(  # the function passes through (1, 1)
            params={"w2": 10.0, "w3": 10.0, "w4": -10.0, "w5": 10.0}, x=1.0, c=0.0, expected=1.0
        ),
        FormulaTestCase.value(  # the function passes through (-1, -1)
            params={"w2": 10.0, "w3": 10.0, "w4": -10.0, "w5": 10.0}, x=-1.0, c=0.0, expected=-1.0
        ),
        FormulaTestCase.interval_bounds(params={"w2": 1.0, "w3": 1.0, "w4": 1.0, "w5": 1.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class QuinticPresentation(FormulaPresentation, formula=Quintic):
    """This class declares what a reader sees of `Quintic`."""

    param_presentations = (
        ParamPresentation("w2", latex_symbol="w_2", meaning=r"The weight of $\x^2 - 1$."),
        ParamPresentation("w3", latex_symbol="w_3", meaning=r"The weight of $\x^3 - \x$."),
        ParamPresentation("w4", latex_symbol="w_4", meaning=r"The weight of $\x^4 - \x^2$."),
        ParamPresentation("w5", latex_symbol="w_5", meaning=r"The weight of $\x^5 - \x^3$."),
    )
    expression = (
        r"\x + \param{w2} (\x^2 - 1) + \param{w3} (\x^3 - \x) + \param{w4} (\x^4 - \x^2) "
        r"+ \param{w5} (\x^5 - \x^3) + \c"
    )
    interval = "[-1, 1]"
    summary = "A quintic whose 4 parameters set its shape, with 1, 3 or 5 roots."
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
