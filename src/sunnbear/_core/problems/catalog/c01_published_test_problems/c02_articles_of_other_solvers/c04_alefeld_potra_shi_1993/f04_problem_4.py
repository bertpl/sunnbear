"""This module holds a formula of Alefeld, Potra, Shi (1993).

The formula comes from the row with the key ``T5.1-4`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class AlefeldPotraShi1993Problem4(Formula):
    """This formula comes from Alefeld, Potra, Shi (1993).

    The survey writes the source's function as ``x^n - a``, with the parameters given per interval, on `[0, 5]`: `a =
    0.2, 1`, `n = 4(2)12`; on `[0.95, 4.05]`: `a = 1`, `n = 8(2)14`; the formula's intervals are `[0, 5]`; `[0.95,
    4.05]`.

    The table pairs each interval with the parameter line beside it. The second interval is printed legibly as `[0.95,
    4.05]`, where Alefeld, Potra, Shi (1995) print `[-0.95, 4.05]`.
    """

    number = (1, 2, 4, 4)
    name = "Problem 4"
    stable_id = "yaxhun6x"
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
                    (1.0, 8.0, 0.95, 4.05, 1.0),
                    (1.0, 10.0, 0.95, 4.05, 1.0),
                    (1.0, 12.0, 0.95, 4.05, 1.0),
                    (1.0, 14.0, 0.95, 4.05, 1.0),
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
            params={"q": 1.0, "n": 8.0, "a": 0.95, "b": 4.05, "c_scale": 1.0},
            x=1.88,
            c=0.0,
            expected=155.0496482665168,
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 10.0, "a": 0.95, "b": 4.05, "c_scale": 1.0},
            x=1.88,
            c=0.0,
            expected=550.541876833177,
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 12.0, "a": 0.95, "b": 4.05, "c_scale": 1.0},
            x=1.88,
            c=0.0,
            expected=1948.3696094791806,
        ),
        FormulaTestCase.value(
            params={"q": 1.0, "n": 14.0, "a": 0.95, "b": 4.05, "c_scale": 1.0},
            x=1.88,
            c=0.0,
            expected=6888.851947743215,
        ),
        FormulaTestCase.interval_bounds(
            params={"q": 0.2, "n": 4.0, "a": 0.0, "b": 5.0, "c_scale": 10.0}, expected=(0.0, 5.0)
        ),
        FormulaTestCase.interval_bounds(
            params={"q": 1.0, "n": 8.0, "a": 0.95, "b": 4.05, "c_scale": 1.0}, expected=(0.95, 4.05)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AlefeldPotraShi1993Problem4Presentation(FormulaPresentation, formula=AlefeldPotraShi1993Problem4):
    """This class declares what a reader sees of `AlefeldPotraShi1993Problem4`."""

    param_presentations = (
        ParamPresentation("q", latex_symbol="q", meaning=r"The value of $\tmp{u}^{\param{n}}$ at the root."),
        ParamPresentation("n", latex_symbol="n"),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Table 5.1, problem 4"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\tmp{u}^{\param{n}} - \param{q}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "An even power, steep toward the upper bound and nearly flat below its 1 simple root on each published "
        "interval."
    )
    notes = (r"$\param{q}$ is the source's parameter $a$.",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
