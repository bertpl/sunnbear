"""This module holds a formula of Le (1985a)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Le1985aFunction3(Formula):
    """This formula comes from Le (1985a).

    The source's function is ``x^n - a``. On ``[0, 5]``, ``a`` is 0.2 or 1, and ``n`` runs from 4 to 12 in steps of 2.
    On ``[-0.95, 4.05]``, ``a`` is 1, and ``n`` runs from 8 to 14 in steps of 2.

    The formula's parameter ``q`` is the source's ``a``; the formula's own parameters ``a`` and ``b`` are the bounds of
    the interval.
    """

    number = (1, 1, 5, 2)
    name = "Function 3"
    stable_id = "x4m42wab"
    param_names = ("q", "n", "a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, q: float, n: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return x**n - q

    def interval_bounds(self, q: float, n: float, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("q", "n", "a", "b", "c_scale"),
                rows=(
                    (0.2, 4.0, 0.0, 5.0, 10.0),
                    (0.2, 6.0, 0.0, 5.0, 10.0),
                    (0.2, 8.0, 0.0, 5.0, 10.0),
                    (0.2, 10.0, 0.0, 5.0, 10.0),
                    (0.2, 12.0, 0.0, 5.0, 10.0),
                    (1.0, 4.0, 0.0, 5.0, 10.0),
                    (1.0, 6.0, 0.0, 5.0, 10.0),
                    (1.0, 8.0, 0.0, 5.0, 10.0),
                    (1.0, 10.0, 0.0, 5.0, 10.0),
                    (1.0, 12.0, 0.0, 5.0, 10.0),
                    (1.0, 8.0, -0.95, 4.05, 10.0),
                    (1.0, 10.0, -0.95, 4.05, 10.0),
                    (1.0, 12.0, -0.95, 4.05, 10.0),
                    (1.0, 14.0, -0.95, 4.05, 10.0),
                ),
                summary="The published parameter values and intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"q": 0.2, "n": 4.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=4.8625
        ),
        FormulaTestCase.value(
            params={"q": 0.2, "n": 4.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.125, expected=-0.19609375
        ),
        FormulaTestCase.value(
            params={"q": 0.2, "n": 6.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=11.190625
        ),
        FormulaTestCase.value(
            params={"q": 0.2, "n": 8.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=25.42890625
        ),
        FormulaTestCase.value(
            params={"q": 0.2, "n": 10.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=57.4650390625
        ),
        FormulaTestCase.value(
            params={"q": 0.2, "n": 12.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=129.546337890625
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 4.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=4.0625
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 6.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=10.390625
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 8.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=24.62890625
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 10.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=56.6650390625
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 12.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, x=1.5, c=0.0, expected=128.746337890625
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 8.0, "a": -0.95, "b": 4.05, "c_scale": 10.0},
            x=0.55,
            c=0.0,
            expected=-0.9916266062109375,
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 10.0, "a": -0.95, "b": 4.05, "c_scale": 10.0},
            x=0.55,
            c=0.0,
            expected=-0.9974670483788086,
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 12.0, "a": -0.95, "b": 4.05, "c_scale": 10.0},
            x=0.55,
            c=0.0,
            expected=-0.9992337821345896,
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 14.0, "a": -0.95, "b": 4.05, "c_scale": 10.0},
            x=0.55,
            c=0.0,
            expected=-0.9997682190957133,
        ),
        FormulaTestCase.interval_bounds(
            params={"q": 0.2, "n": 4.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, expected=(0.0, 5.0)
        ),
        FormulaTestCase.interval_bounds(
            params={"q": 1.0, "n": 8.0, "a": -0.95, "b": 4.05, "c_scale": 10.0}, expected=(-0.95, 4.05)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Le1985aFunction3Presentation(FormulaPresentation, formula=Le1985aFunction3):
    """This class declares what a reader sees of `Le1985aFunction3`."""

    param_presentations = (
        ParamPresentation("q", latex_symbol="q", meaning=r"The value of $\tmp{u}^{\param{n}}$ at the root."),
        ParamPresentation("n", latex_symbol="n"),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Section 5, function 3"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\tmp{u}^{\param{n}} - \param{q}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"An even power, flatter around its minimum and steeper toward the upper bound for larger $\param{n}$, with"
        r" 1 simple root."
    )
    notes = (r"$\param{q}$ is the source's parameter $a$.",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
