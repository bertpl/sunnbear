"""This module holds a formula of Ismuniyarto, Pinheiro, Sokhna (2025)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class IsmuniyartoPinheiroSokhna2025Section3(Formula):
    """This formula comes from Ismuniyarto, Pinheiro, Sokhna (2025).

    The function, derived from the source's 2 equations, is ``-2000*1.2^n/(1.2^n - 1) + 50*n/(1.2^n - 1) + 3750 -
    (-600*(1 + 0.20)^n/(1.2^n - 1) + 200*n/(1.2^n - 1))``; the formula's interval is ``[2, 10]``.

    The variable is the year `n`. The article does not print `f(n)`, which is the AMD equation minus the Intel Pentium
    equation. The article prints the 2 equations as:

    - Intel Pentium: `A_t = -600*(1 + 0.20)^n/(1.2)^(n - 1) + 200*n/1.2^(n - 1)`
    - AMD: `A_t = -2000*(1..2)^n/(1.2)^(n - 1) + [50*n/(1.2)^(n - 1)] + 3750`

    The article has 2 misprints:

    - each printed denominator, `(1.2)^(n - 1)` or `1.2^(n - 1)`, stands for `1.2^n - 1`;
    - the printed `(1..2)` stands for `1.2`.

    With both misprints corrected, the difference of the 2 equations reproduces every value of `f(n)` in Table 2 and the
    printed `f(a)*f(b) = -2711558.49`. With the denominators as printed, the difference has the same sign at 2 and at
    10.

    Bisection gives the root 3.22949. The article gives no starting points for the secant method; Table 2's secant
    iterates follow from the first starting point 10 and the second starting point 2, but its first relative error,
    0.76560, is measured from 10.
    """

    number = (1, 5, 3, 1)
    name = "Section 3"
    stable_id = "rmjka1rr"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return (
            -2000 * 1.2**x / (1.2**x - 1)
            + 50 * x / (1.2**x - 1)
            + 3750
            - (-600 * (1 + 0.20) ** x / (1.2**x - 1) + 200 * x / (1.2**x - 1))
        )

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (2.0, 10.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=4.4, c=0.0, expected=675.8506311323191),
        FormulaTestCase.value(params={}, x=4.4, c=0.2, expected=-856.170946467351),
        FormulaTestCase.interval_bounds(params={}, expected=(2.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class IsmuniyartoPinheiroSokhna2025Section3Presentation(
    FormulaPresentation, formula=IsmuniyartoPinheiroSokhna2025Section3
):
    """This class declares what a reader sees of `IsmuniyartoPinheiroSokhna2025Section3`."""

    param_presentations = ()
    location_in_publication = "§3"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = (
        r"- \frac{2000 {1.2}^{\tmp{u}}}{{1.2}^{\tmp{u}} - 1} + \frac{50 \tmp{u}}{{1.2}^{\tmp{u}} - "
        r"1} + 3750 - \left(- \frac{600 \left(1 + 0.2\right)^{\tmp{u}}}{{1.2}^{\tmp{u}} - 1} + "
        r"\frac{200 \tmp{u}}{{1.2}^{\tmp{u}} - 1}\right)"
    )
    interval = "[2, 10]"
    summary = (
        r"A break-even equation in the year $\tmp{u}$, with 1 root, steepest at the lower bound, below which lies a"
        r" pole at $\x = 10 \c$."
    )
    notes = (r"$\tmp{u}$ is the source's variable $n$, the year.",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
