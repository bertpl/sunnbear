"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the rows with the keys ``§2.2 Ex. 3; Fig. 2.5; 2.5-1(c)``, ``2.1-5(a); 2.5-8`` and ``2.2-10`` in
the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class BurdenFairesBurden2016Example3(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The source prints 3 functions that differ only in the values of some constants; with those constants replaced by
    parameters, the 3 functions become 1 function, ``x - k^-x``:

    - §2.2 Ex. 3; Fig. 2.5; 2.5-1(c), with ``k = 3``: ``x = 3^-x``; the formula's interval is ``[0, 1]``
    - 2.1-5(a); 2.5-8, with ``k = 2``: ``x - 2^-x``; the formula's interval is ``[0, 1]``
    - 2.2-10, with ``k = 2``: ``x = 2^-x``; the formula's interval is ``[1/3, 1]``

    The value ``1/3`` is rounded to 12 significant digits, the most that a parameter value holds.

    §2.2 Ex. 3; Fig. 2.5; 2.5-1(c): Unique fixed point on `[0, 1]`, which Theorem 2.3 cannot show, since `abs(g'(0)) =
    log(3) > 1`. 2.5-1(c) applies Aitken's method to the iteration from `p0 = 0.5`.

    2.1-5(a); 2.5-8: Bisection to `1E-5` (2.1-5); Steffensen's method to `1E-4`, compared with 2.2-10 (2.5-8). Its root
    is the fixed point of 2.2-10's `x = 2^-x`.

    2.2-10: As 2.2-9, to `1E-4`.
    """

    number = (1, 4, 7, 6)
    name = "Example 3"
    stable_id = "tf25is6d"
    param_names = ("k", "a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, k: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return x - k**-x

    def interval_bounds(self, k: float, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("k", "a", "b", "c_scale"),
                rows=((3.0, 0.0, 1.0, 1.0), (2.0, 0.0, 1.0, 1.0), (2.0, 0.333333333333, 1.0, 1.0)),
                summary="The published parameter values and intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"k": 3.0, "a": 0.0, "b": 1.0, "c_scale": 1.0}, x=0.3, c=0.0, expected=-0.4192230933248644
        ),
        FormulaTestCase.value(
            params={"k": 3.0, "a": 0.0, "b": 1.0, "c_scale": 1.0}, x=0.3, c=0.25, expected=-0.8965508226401593
        ),
        FormulaTestCase.value(
            params={"k": 2.0, "a": 0.0, "b": 1.0, "c_scale": 1.0}, x=0.3, c=0.0, expected=-0.5122523963562355
        ),
        FormulaTestCase.value(
            params={"k": 2.0, "a": 0.333333333333, "b": 1.0, "c_scale": 1.0},
            x=0.533333,
            c=0.0,
            expected=-0.15762359962874264,
        ),
        FormulaTestCase.interval_bounds(params={"k": 3.0, "a": 0.0, "b": 1.0, "c_scale": 1.0}, expected=(0.0, 1.0)),
        FormulaTestCase.interval_bounds(
            params={"k": 2.0, "a": 0.333333333333, "b": 1.0, "c_scale": 1.0}, expected=(0.333333333333, 1.0)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Example3Presentation(FormulaPresentation, formula=BurdenFairesBurden2016Example3):
    """This class declares what a reader sees of `BurdenFairesBurden2016Example3`."""

    param_presentations = (
        ParamPresentation("k", latex_symbol="k"),
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "§2.2 Example 3; Fig. 2.5; Exercises 2.5-1(c), 2.1-5(a), 2.5-8, 2.2-10"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\tmp{u} - \param{k}^{- \tmp{u}}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        r"An increasing, concave function with 1 root, at $\param{c_scale} \c$ plus the fixed point of "
        r"$\param{k}^{-\tmp{u}}$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
