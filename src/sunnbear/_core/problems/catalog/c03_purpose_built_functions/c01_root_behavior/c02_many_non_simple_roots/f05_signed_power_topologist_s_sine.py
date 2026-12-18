"""This formula is the signed power of the topologist's sine ``g = sin(1/x - c)``, whose roots accumulate at 0."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsSinePhase
from sunnbear._core.utils.math_functions import (
    signed_power,
    tiny_linear_term,
    topologists_sine,
    topologists_sine_maximum,
)


class SignedPowerTopologistsSine(Formula):
    """`SignedPowerTopologistsSine` is the `signed_power` of ``g`` with the power ``p``, plus a tiny linear term.

    ``g`` is ``topologists_sine(x, c)``, which is ``sin(1/x - c)`` for ``x > 0`` and -1 at ``x = 0``, on the interval
    ``[0, topologists_sine_maximum(k)]``, which ends at the ``k``-th maximum of the sine, counted from the right.

    The roots of ``g`` accumulate at ``x = 0``. The power makes each of them steep below ``p = 1`` and flat above it.

    Scaled to the interval's width, ``k`` acts as a frequency of the sine that keeps ``g = 1`` at the upper bound at
    ``c = 0``.

    The linear term ``TINY_LINEAR_TERM_SLOPE*g`` keeps the function from being exactly 0 next to its flat roots, where a
    large power of ``abs(g)`` underflows, as `SignedPower1` explains for the same term.

    ``c`` is the phase of the sine, so it moves every root, and the roots still accumulate at ``x = 0``.
    """

    number = (3, 1, 2, 5)
    name = "Signed power - topologist's sine"
    param_names = ("p", "k")

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float, k: float) -> float:
        """Evaluate the signed power of ``g`` with the power ``p``, plus the tiny linear term."""
        g = topologists_sine(x, c)
        return signed_power(g, p) + tiny_linear_term(g)

    def interval_bounds(self, p: float, k: float) -> tuple[float, float]:
        """Return the interval ``[0, topologists_sine_maximum(k)]``."""
        return (0.0, topologists_sine_maximum(k))

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipes of steep and of flat roots, each far from and close to ``p = 1``.

        Each recipe combines its range of ``p`` with the same ``k``. Close to ``p = 1``, the difficulty changes fastest,
        so the 2 recipes there take linear steps of ``p``; farther away, the difficulty levels off, and the steps grow
        with ``p``.
        """
        k_axis = ParamAxis("k", 0.0, 9.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER)
        k_summary = r"combined with $\param{k}$ from 1 to 512, the integers nearest to $2^0$ to $2^9$"
        return (
            ParamSubsetGrid(
                axes=(ParamAxis("p", -4.0, -1.0, 0.1, ParamNotation.POW2), k_axis),
                n_tuples=100,
                summary=(
                    rf"Steep roots: $\param{{p}}$ from $2^{{-4}}$ to $2^{{-1}}$, {k_summary}. Below $2^{{-4}}$, the "
                    "test problems hardly get harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("p", 0.5, 1.0, 0.01), k_axis),
                n_tuples=100,
                summary=rf"Steep roots, power close to 1: $\param{{p}}$ from 0.5 to 1, {k_summary}.",
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("p", 1.0, 2.0, 0.02), k_axis),
                n_tuples=100,
                summary=rf"Flat roots, power close to 1: $\param{{p}}$ from 1 to 2, {k_summary}.",
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("p", 1.0, 5.0, 0.1, ParamNotation.POW2), k_axis),
                n_tuples=100,
                summary=(
                    rf"Flat roots: $\param{{p}}$ from 2 to $2^5$, {k_summary}. Above $2^5$, the test problems get "
                    "easier."
                ),
            ),
        )

    def is_param_tuple_valid(self, p: float, k: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return p > 0.0 and p != 1.0 and k >= 1.0 and k == int(k)

    test_cases = (
        # at the 1st maximum, x = 2/pi, the sine's argument is pi/2 - c: at c = pi/3, g = sin(pi/6) = 1/2
        FormulaTestCase.value(params={"p": 2.0, "k": 1.0}, x=2.0 / math.pi, c=math.pi / 3.0, expected=0.25, rtol=1e-14),
        # and at c = -pi/6, g = sin(2*pi/3) = sqrt(3)/2
        FormulaTestCase.value(
            params={"p": 2.0, "k": 1.0}, x=2.0 / math.pi, c=-math.pi / 6.0, expected=0.75, rtol=1e-14
        ),
        # at the 2nd maximum, x = 2/(5*pi), the sine's argument is 5*pi/2 - c: at c = pi/3, g = sin(13*pi/6) = 1/2
        FormulaTestCase.value(
            params={"p": 0.5, "k": 2.0}, x=2.0 / (5.0 * math.pi), c=math.pi / 3.0, expected=math.sqrt(0.5), rtol=1e-14
        ),
        FormulaTestCase.value(params={"p": 3.0, "k": 4.0}, x=0.0, c=0.4, expected=-1.0, rtol=1e-14),
        FormulaTestCase.invalid(params={"p": 1.0, "k": 1.0}),
        FormulaTestCase.invalid(params={"p": 0.0, "k": 1.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "k": 0.0}),
        FormulaTestCase.invalid(params={"p": 2.0, "k": 1.5}),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "k": 1.0}, expected=(0.0, 2.0 / math.pi)),
        FormulaTestCase.interval_bounds(params={"p": 2.0, "k": 3.0}, expected=(0.0, 2.0 / (9.0 * math.pi))),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SignedPowerTopologistsSinePresentation(FormulaPresentation, formula=SignedPowerTopologistsSine):
    """This class declares what a reader sees of `SignedPowerTopologistsSine`."""

    param_presentations = (
        ParamPresentation("p", latex_symbol="p", meaning="The power of the sine."),
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning="The index of the sine's maximum at which the interval ends, counted from the right.",
        ),
    )
    definitions = (
        (
            r"\tmp{g}",
            r"\begin{cases} \sin\left(\frac{1}{\x} - \c\right) & \text{if } \x \ge 10^{-300} \\ -1 & \text{otherwise} "
            r"\end{cases}",
        ),
    )
    expression = r"\signedpower{\tmp{g}}{\param{p}} + \tinylinearterm{\tmp{g}}"
    interval = r"\left[0, \frac{1}{\left(2 \param{k} - \frac{3}{2}\right) \pi}\right]"
    summary = (
        r"The topologist's sine $\sin(1/\x)$ raised to a power, with its sign kept: its roots accumulate at $\x = 0$, "
        r"and are steep below $\param{p} = 1$ and flat above it."
    )
    notes = (
        r"Below $\param{p} = 1$, each root is steep, and above it, each root is flat. The roots accumulate at "
        r"$\x = 0$, where the sine oscillates ever faster.",
        r"The interval ends at the $\param{k}$-th maximum of the sine, counted from the right. Scaled to the "
        r"interval's width, a larger $\param{k}$ makes the sine oscillate faster. At $\c = 0$, $\tmp{g}$ is 1 at the "
        r"upper bound for every $\param{k}$.",
        r"This formula builds on the test problem “Ill-behaved function 10” of Oliveira and Takahashi (2021), the "
        r"same sine on $[0, 2]$, shifted along $\x$, an interval that no $\param{k}$ gives.",
        r"$\tmp{g}$ is $-1$ wherever $1/\x$ exceeds $10^{300}$, close to where $1/\x$ overflows in float64.",
        r"Next to a flat root, a large power of $|\tmp{g}|$ underflows to 0, so the function is "
        r"$\tinylinearterm{\tmp{g}}$ alone there.",
    )
    param_conditions = (
        r"$\param{p} > 0$ and $\param{p} \ne 1$, because $\param{p} = 1$ gives the plain topologist's sine",
        r"$\param{k}$ is an integer of at least 1",
    )
    effect_of_c = ShiftsSinePhase()
