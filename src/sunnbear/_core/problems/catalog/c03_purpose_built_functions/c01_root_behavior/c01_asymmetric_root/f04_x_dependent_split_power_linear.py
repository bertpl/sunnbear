"""This formula is the split power of ``u = x - c``, with 2 powers that change along the interval."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import split_power, tiny_linear_term

# ``exp(s*x)`` stays below 10^44 and its reciprocal above 10^-44 on the interval, far from overflow and underflow.
_HIGHEST_S = 100.0


class XDependentSplitPowerLinear(Formula):
    """`XDependentSplitPowerLinear` is the `split_power` of ``u = x - c`` with powers ``exp(s*x)`` and ``exp(-s*x)``.

    The interval is ``[-1, 1]``. With ``h(x) = exp(s*x)``, the power below the root, where ``u`` is negative, is
    ``h(x)``; above it, the power is ``1/h(x)``.

    The root lies at ``x = c``, where the 2 powers are ``exp(s*c)`` below the root and ``exp(-s*c)`` above it. So ``c``
    sets how far the 2 sides of the root differ:

    - for ``c > 0``, the side below the root is flat and the side above it is steep;
    - for ``c < 0``, the 2 sides are the other way around;
    - at ``c = 0``, both powers are 1 at the root, which is then simple.

    ``s`` sets how fast the powers change along the interval, and can take any value above 0 and at most `_HIGHEST_S`.

    The function adds the linear term ``TINY_LINEAR_TERM_SLOPE*u``, which keeps the function from being exactly 0 next
    to the flat side of the root, where a large power of ``abs(u)`` underflows, as `SignedPower1` explains for the same
    term.

    ``c`` shifts ``u``, and ``h(x)`` does not depend on ``c``, so ``c`` moves the root, but not the powers at each
    x-value.
    """

    number = (3, 1, 1, 4)
    name = "X-dependent split power - linear"
    param_names = ("s",)

    @staticmethod
    def parametrized_fun(x: float, c: float, s: float) -> float:
        """Evaluate the split power of ``u`` with the powers ``h(x)`` and ``1/h(x)``, plus the tiny linear term."""
        u = x - c
        h = math.exp(s * x)
        return split_power(u, p_neg=h, p_pos=1.0 / h) + tiny_linear_term(u)

    def interval_bounds(self, s: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 where the powers change strongly along the interval, and 1 where they stay nearly 1.

        Their ``s`` values are those of the recipes of `XDependentSplitPowerSine`, so that the 2 formulas cover the same
        rates of change of the powers. The recipes stop at ``s = 10``, below `_HIGHEST_S`, because the test problems are
        hardest at ``s`` of about 3 and get easier above it.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("s", 0.1, 10.0, 0.1),),
                summary=r"Strong change of the powers: $\param{s}$ from 0.1 to 10.",
            ),
            ParamProductGrid(
                axes=(ParamAxis("s", -3.0, -1.0, 0.1, ParamNotation.POW10),),
                summary=r"Nearly a straight line: $\param{s}$ from $10^{-3}$ to $10^{-1}$.",
            ),
        )

    def is_param_tuple_valid(self, s: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return 0.0 < s <= _HIGHEST_S

    test_cases = (
        # at x = 0 both powers are 1, so f is u: -1/2 at c = 1/2
        FormulaTestCase.value(params={"s": 2.0}, x=0.0, c=0.5, expected=-0.5),
        # at s = ln(2), u = -1/2 below the root at x = 1/2 takes the power h(1/2) = sqrt(2)
        FormulaTestCase.value(params={"s": math.log(2.0)}, x=0.5, c=1.0, expected=-(0.5 ** math.sqrt(2.0)), rtol=1e-14),
        # and u = 1/4 above the root at x = -1/2 takes the power 1/h(-1/2) = sqrt(2)
        FormulaTestCase.value(
            params={"s": math.log(2.0)}, x=-0.5, c=-0.75, expected=0.25 ** math.sqrt(2.0), rtol=1e-14
        ),
        FormulaTestCase.value(params={"s": 2.0}, x=0.3, c=0.3, expected=0.0),  # the root
        FormulaTestCase.invalid(params={"s": 0.0}),
        FormulaTestCase.invalid(params={"s": 101.0}),
        FormulaTestCase.interval_bounds(params={"s": 1.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class XDependentSplitPowerLinearPresentation(FormulaPresentation, formula=XDependentSplitPowerLinear):
    """This class declares what a reader sees of `XDependentSplitPowerLinear`."""

    param_presentations = (
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=r"How fast the powers $\fn{h}(\x)$ and $1 / \fn{h}(\x)$ change along the interval.",
        ),
    )
    definitions = (
        (r"\fn{h}(\x)", r"e^{\param{s} \x}"),
        (r"\tmp{u}", r"\x - \c"),
    )
    expression = r"\splitpower{\tmp{u}}{\fn{h}(\x)}{1 / \fn{h}(\x)} + \tinylinearterm{\tmp{u}}"
    interval = "[-1, 1]"
    summary = (
        "A line raised to 2 powers that change along the interval, each the reciprocal of the other: one below the "
        "root and one above it. Depending on where the root lies, one of its sides is steep and the other flat."
    )
    notes = (
        r"At the root, $\x = \c$, the power below the root is $e^{\param{s} \c}$ and the power above it is "
        r"$e^{-\param{s} \c}$.",
        r"For $\c > 0$, the side below the root is flat and the side above it is steep; for $\c < 0$, the 2 sides are "
        r"the other way around. At $\c = 0$, the root is simple.",
        r"Next to the flat side of the root, a large power of $|\tmp{u}|$ underflows to 0, so the function is "
        r"$\tinylinearterm{\tmp{u}}$ alone there.",
        r"For a negative $\param{s}$, the power at each bound would be above 1. Where $|\tmp{u}|$ at a bound is below "
        r"1, $|f|$ there would then shrink quickly as the root approaches that bound, and the calibrated range of $\c$ "
        r"would narrow. So $\param{s}$ is positive.",
    )
    param_conditions = (r"$0 < \param{s} \le 100$, so that $f$ stays far from overflow and underflow",)
    effect_of_c = OtherEffectOfC(sentence="Shifts the line along the x-axis, and leaves the powers in place.")
