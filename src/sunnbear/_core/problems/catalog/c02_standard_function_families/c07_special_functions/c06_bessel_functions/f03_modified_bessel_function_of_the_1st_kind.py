"""This formula is the modified Bessel function of the 1st kind, minus its value at the root: ``I_nu(y) - I_nu(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    HALF_LINE_POSITION_LATEX,
    shifted_or_stretched_position_and_offsets,
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.catalog.presentation_notes import root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import (
    HIGHEST_N_DECADES_OF_FUNCTION_VALUES,
    bessel_iv,
    bessel_iv_difference,
)

# `_HIGHEST_ORDER` is the largest order for which `bessel_iv` is verified; above it, `bessel_iv` returns NaN.
_HIGHEST_ORDER = 100.0
# Some solvers square the function's values. `_HIGHEST_Y` therefore keeps the values below about the square root of
# ``10^HIGHEST_N_DECADES_OF_FUNCTION_VALUES``: the largest value of any order at `_HIGHEST_Y`, ``I_0(350)``, is about
# ``10^150.3``. `_LOWEST_LEVEL`, the inverse of that square root, is the lowest allowed value of ``I_nu(r)``, the level
# that the formula subtracts.
_HIGHEST_Y = 350.0
_LOWEST_LEVEL = 10.0 ** (-0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)


class ModifiedBesselFunctionOfTheFirstKind(Formula):
    """`ModifiedBesselFunctionOfTheFirstKind` is ``I_nu(y) - I_nu(r)`` on ``[0, b]``.

    ``I_nu`` is the modified Bessel function of the 1st kind of the real order ``nu``. Unlike the Bessel function of the
    1st kind, it does not oscillate. ``I_nu`` always increases: it starts as ``(y/2)^nu/Gamma(nu + 1)``, and grows as
    ``exp(y)/sqrt(2*pi*y)`` for a large ``y``.

    - ``nu`` is the order, from 0 to 100. The higher it is, the flatter the function's start.
    - ``r`` is the root at ``c = 0``.
    - ``b`` is the upper bound of the interval, above ``r``.

    ``c`` moves the root to ``x = r + c``. ``y`` is x, shifted for ``c <= 0`` and stretched about 0 for ``c > 0``, so
    that ``y`` is never negative; `shifted_or_stretched_position_and_offsets` computes ``y``.

    The root stays inside the interval, so ``c`` is at least ``-r``. For ``c <= 0``, ``y`` is ``x - c``, so ``y`` is at
    most ``b + r``. The parameter conditions therefore limit ``b + r``.

    `bessel_iv_difference` computes the difference, with full precision next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §10.25 for the definition, and §10.30 for the behavior next
          to 0 and at a large argument. https://dlmf.nist.gov/10.25
    """

    number = (2, 7, 6, 3)
    name = "Modified Bessel function of the 1st kind"
    stable_id = "ex4fo3a0"
    param_names = ("nu", "r", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, r: float, b: float) -> float:
        """Evaluate ``I_nu(y) - I_nu(r)``."""
        y, _, u = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        return bessel_iv_difference(nu, y, u, r)

    def interval_bounds(self, nu: float, r: float, b: float) -> tuple[float, float]:
        """Return the interval ``[0, b]``."""
        return (0.0, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: roots on the flat start, and intervals that reach far into the growth.

        - The flat start: ``nu`` from 1 to 50, ``r`` from 2^-4 to 8, and ``b`` from 1 to 32.
        - The growth: ``nu`` from 0 to 50, ``r`` from 1 to 64, and ``b`` from 40 to 340.

        ``nu`` goes no higher, because the difficulty hardly rises beyond an order of about 40.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", 1.0, 50.0, 1.0),
                    ParamAxis("r", -4.0, 3.0, 0.1, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 5.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=240,
                summary=(
                    "The root lies on the flat start of the function. The higher the order, the flatter the start, and "
                    "the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", 0.0, 50.0, 1.0),
                    ParamAxis("r", 0.0, 6.0, 0.1, ParamNotation.POW2),
                    ParamAxis("b", 40.0, 340.0, 5.0),
                ),
                n_tuples=200,
                summary=(
                    "The interval reaches far into the exponential growth. The further it reaches, the harder the test "
                    "problems."
                ),
            ),
        )

    def is_param_tuple_valid(self, nu: float, r: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (0.0 <= nu <= _HIGHEST_ORDER and 0.0 < r < b and b + r <= _HIGHEST_Y):
            return False
        else:
            return bessel_iv(nu, r) >= _LOWEST_LEVEL

    test_cases = (
        # I_(1/2)(x) = sqrt(2/(pi*x))*sinh(x)
        FormulaTestCase.value(params={"nu": 0.5, "r": 1.0, "b": 8.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"nu": 0.5, "r": 1.0, "b": 8.0},
            x=0.0,
            c=0.0,
            expected=-math.sqrt(2.0 / math.pi) * math.sinh(1.0),
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"nu": 0.5, "r": 1.0, "b": 8.0},
            x=4.0,
            c=0.0,
            expected=math.sqrt(2.0 / math.pi) * (0.5 * math.sinh(4.0) - math.sinh(1.0)),
            rtol=1e-14,
        ),
        # c = 1 stretches x about 0 by the factor 1/2, so x = 8 is y = 4
        FormulaTestCase.value(params={"nu": 0.5, "r": 1.0, "b": 8.0}, x=2.0, c=1.0, expected=0.0),
        FormulaTestCase.value(
            params={"nu": 0.5, "r": 1.0, "b": 8.0},
            x=8.0,
            c=1.0,
            expected=math.sqrt(2.0 / math.pi) * (0.5 * math.sinh(4.0) - math.sinh(1.0)),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"nu": -0.5, "r": 1.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"nu": 100.5, "r": 1.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"nu": 0.5, "r": 0.0, "b": 8.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"nu": 0.5, "r": 8.0, "b": 8.0}),
        FormulaTestCase.invalid(params={"nu": 0.5, "r": 11.0, "b": 340.0}),  # I_nu gets too large at the upper bound
        FormulaTestCase.invalid(params={"nu": 50.0, "r": 2.0**-6, "b": 8.0}),  # I_nu is too small at the root
        FormulaTestCase.interval_bounds(params={"nu": 0.5, "r": 1.0, "b": 8.0}, expected=(0.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedBesselFunctionOfTheFirstKindPresentation(
    FormulaPresentation, formula=ModifiedBesselFunctionOfTheFirstKind
):
    """This class declares what a reader sees of `ModifiedBesselFunctionOfTheFirstKind`."""

    param_presentations = (
        ParamPresentation(
            "nu",
            latex_symbol=r"\nu",
            meaning=r"The order of $I_{\param{nu}}$. The higher it is, the flatter the function's start.",
        ),
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = (
        (r"\fn{F_r}(\x)", r"I_{\param{nu}}(\x) - I_{\param{nu}}(\param{r})"),
        (r"\tmp{y}", HALF_LINE_POSITION_LATEX),
        (r"\tmp{u}", r"\tmp{y} - \param{r}"),
    )
    expression = r"\fn{F_r}(\tmp{y})"
    interval = r"[0, \param{b}]"
    summary = (
        "The modified Bessel function of the 1st kind of a real order, minus a level, with 1 root. The function starts "
        "like a power of its argument, flatter for a higher order, and then grows like an exponential."
    )
    notes = (
        r"$I_{\param{nu}}$ is the modified Bessel function of the 1st kind of order $\param{nu}$. Unlike the Bessel "
        r"function of the 1st kind, it does not oscillate. Next to 0, it is about "
        r"$\left(\frac{\x}{2}\right)^{\param{nu}} / \Gamma(\param{nu} + 1)$, and for a large $\x$ "
        r"about $\frac{e^{\x}}{\sqrt{2 \pi \x}}$.",
        shifts_or_stretches_x_note(),
        root_moves_by_c_note(r"\param{r}"),
        r"Next to the root, $\fn{F_r}(\tmp{y})$ is computed as the Taylor series of $I_{\param{nu}}$ in powers of "
        r"$\tmp{u}$, without its constant term, so that the difference keeps full precision there.",
        shifted_or_stretched_position_and_offsets_note(),
        r"The recipes take no order above 50, because the difficulty of the test problems hardly rises beyond an order "
        "of about 40.",
    )
    param_conditions = (
        r"$0 \le \param{nu} \le 100$",
        r"$0 < \param{r} < \param{b}$, so that the root lies inside the interval",
        r"$\param{b} + \param{r} \le 350$ and $I_{\param{nu}}(\param{r}) \ge 10^{-150}$, because some solvers square "
        r"the function's values, and $\c$ can take $\tmp{y}$ up to $\param{b} + \param{r}$",
    )
    effect_of_c = ShiftsOrStretchesX()
