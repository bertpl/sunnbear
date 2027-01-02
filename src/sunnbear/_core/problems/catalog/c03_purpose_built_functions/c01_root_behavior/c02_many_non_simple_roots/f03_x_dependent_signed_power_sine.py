"""This formula is the signed power of ``g = sin(0.5*pi*n*x - c)``, with a power that changes along the interval."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import signed_power, tiny_linear_term

from .helpers import is_valid_root_count

# At the upper bound, ``abs(f)`` is ``cos(c)^exp(s)``, which falls quickly as ``abs(c)`` grows when ``exp(s)`` is large,
# so the c-range narrows as ``s`` grows; the limit on ``s`` keeps that range wide enough to sample ``c``.
_HIGHEST_S = 10.0


class XDependentSignedPowerSineParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `XDependentSignedPowerSine`."""

    N_IS_ODD_AND_AT_LEAST_3 = r"$\param{n}$ is an odd integer of at least 3"
    S_IS_IN_RANGE = (
        r"$0 < \param{s} \le 10$, so that the range of $\c$ stays wide enough: at the upper bound, $|f|$ is "
        r"$\cos(\c)^{e^{\param{s}}}$, which falls quickly as $|\c|$ grows when $e^{\param{s}}$ is large"
    )


class XDependentSignedPowerSine(Formula):
    """`XDependentSignedPowerSine` is the `signed_power` of ``g`` with the power ``h(x)``, plus a tiny linear term.

    ``g`` is ``sin(0.5*pi*n*x - c)`` and ``h(x)`` is ``exp(s*x)``, on ``[-1, 1]``.

    The power runs from ``exp(-s)`` at the lower bound, through 1 at ``x = 0``, to ``exp(s)`` at the upper bound. So the
    roots are steep left of ``x = 0``, close to those of the plain sine near it, and flat right of it. A root at
    ``x = 0`` is simple, because the power there is 1.

    ``n`` is the number of roots in the interval, an odd whole number of at least 3. ``s`` sets how fast the power
    changes along the interval, any value above 0 and at most `_HIGHEST_S`.

    The linear term ``TINY_LINEAR_TERM_SLOPE*g`` keeps the function from being exactly 0 next to its flat roots, where a
    large power of ``abs(g)`` underflows, as `SignedPower1` explains for the same term.

    ``c`` is the phase of the sine, and the power does not depend on ``c``, so ``c`` moves the roots, but not the power
    at each x-value.
    """

    number = (3, 1, 2, 3)
    name = "X-dependent signed power - sine"
    stable_id = "dt8ji7xb"
    param_names = ("n", "s")
    param_conditions = (XDependentSignedPowerSineParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, s: float) -> float:
        """Evaluate the signed power of ``g`` with the power ``exp(s*x)``, plus the tiny linear term."""
        g = math.sin(0.5 * math.pi * n * x - c)
        return signed_power(g, math.exp(s * x)) + tiny_linear_term(g)

    def interval_bounds(self, n: float, s: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipes of few roots, of many roots, and of a power that is nearly 1 everywhere.

        - Each recipe holds both ``n`` = 3, 7, 11, … and ``n`` = 5, 9, 13, …, because with few roots,
          ``n`` = 3, 7, 11, … gives much harder test problems, unless ``s`` is small.
        - ``n`` stops at about 1000: with that many roots, the 2 sequences of ``n`` give the same difficulty, and the
          difficulty falls slowly with ``n``.
        - ``s`` stops at 5, because the difficulty peaks at ``s`` between 3 and 5.
        """
        few_roots_n_axis = ParamAxis("n", 3.0, 31.0, 2.0)
        return (
            ParamProductGrid(
                axes=(few_roots_n_axis, ParamAxis("s", 0.1, 5.0, 0.05)),
                n_tuples=250,
                summary=(
                    "Few roots, from steep ones on the interval's left to flat ones on its right, with a slight to "
                    "extreme contrast between them. The hardest test problems of this formula have the fewest roots "
                    "and a strong contrast."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 5.0, 10.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("s", 0.1, 5.0, 0.1),
                ),
                n_tuples=100,
                summary=(
                    "Many roots, up to over 1000, from steep ones on the interval's left to flat ones on its right, "
                    "with a slight to extreme contrast between them. The difficulty rises with that contrast, and then "
                    "levels off."
                ),
            ),
            ParamProductGrid(
                axes=(few_roots_n_axis, ParamAxis("s", -3.0, -1.0, 0.1, ParamNotation.POW10)),
                n_tuples=50,
                summary=(
                    "Few roots, all of them nearly like those of a plain sine, which gives the easiest test problems "
                    "of this formula."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, s: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = XDependentSignedPowerSineParamConditions
        if not is_valid_root_count(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_ODD_AND_AT_LEAST_3)
        elif not 0.0 < s <= _HIGHEST_S:
            return ParamTupleValidity.new_invalid(conditions.S_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at x = 0 the power is 1, so f is g: sin(pi/6) = 1/2 at c = -pi/6
        FormulaTestCase.value(params={"n": 3.0, "s": 2.0}, x=0.0, c=-math.pi / 6.0, expected=0.5, rtol=1e-14),
        # at s = ln(2), the power is 2 at the upper bound, where g = sin(11*pi/6) = -1/2 at c = -pi/3
        FormulaTestCase.value(
            params={"n": 3.0, "s": math.log(2.0)}, x=1.0, c=-math.pi / 3.0, expected=-0.25, rtol=1e-14
        ),
        # and the power is 1/2 at the lower bound, where g = sin(pi/6) = 1/2 at c = pi/3
        FormulaTestCase.value(
            params={"n": 3.0, "s": math.log(2.0)}, x=-1.0, c=math.pi / 3.0, expected=math.sqrt(0.5), rtol=1e-14
        ),
        FormulaTestCase.value(params={"n": 3.0, "s": 2.0}, x=0.0, c=0.0, expected=0.0),  # x = 0 is the middle root
        FormulaTestCase.invalid(params={"n": 1.0, "s": 1.0}),
        FormulaTestCase.invalid(params={"n": 4.0, "s": 1.0}),
        FormulaTestCase.invalid(params={"n": 3.5, "s": 1.0}),
        FormulaTestCase.invalid(params={"n": 3.0, "s": 0.0}),
        FormulaTestCase.invalid(params={"n": 3.0, "s": 11.0}),
        FormulaTestCase.interval_bounds(params={"n": 3.0, "s": 1.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class XDependentSignedPowerSinePresentation(FormulaPresentation, formula=XDependentSignedPowerSine):
    """This class declares what a reader sees of `XDependentSignedPowerSine`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of roots in the interval."),
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=r"How fast the power $\fn{h}(\x)$ changes along the interval.",
        ),
    )
    definitions = (
        (r"\fn{h}(\x)", r"e^{\param{s} \x}"),
        (r"\tmp{g}", r"\sin\left(\frac{\pi}{2} \param{n} \x - \c\right)"),
    )
    expression = r"\signedpower{\tmp{g}}{\fn{h}(\x)} + \tinylinearterm{\tmp{g}}"
    interval = "[-1, 1]"
    summary = (
        "A sine raised to a power that grows along the interval, with its sign kept: its roots go from steep on the "
        "left, through roots like those of a plain sine in the middle, to flat on the right."
    )
    notes = (
        r"The power $\fn{h}(\x)$ runs from $e^{-\param{s}}$ at the lower bound, through 1 at $\x = 0$, to "
        r"$e^{\param{s}}$ at the upper bound. A root where the power is below 1 is steep, and a root where it is above "
        "1 is flat.",
        r"With up to about 30 roots, the test problems at $\param{n}$ = 3, 7, 11, … are much harder than at "
        r"$\param{n}$ = 5, 9, 13, …, unless $\param{s}$ is small. With many roots, that difference disappears.",
        r"At $\param{n}$ = 3, 7, 11, … and every $\c \ne 0$, bisection's first probe, at $\x = 0$, keeps the half of "
        "the interval that does not hold the middle root. So bisection never ends at the middle root, where the power "
        "is about 1 and the root is like that of a plain sine.",
        r"Next to a flat root, a large power of $|\tmp{g}|$ underflows to 0, so the function is "
        r"$\tinylinearterm{\tmp{g}}$ alone there.",
        r"A negative $\param{s}$ would give the mirror image, with $\x$, $f$ and $\c$ negated, so $\param{s}$ is "
        "positive.",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the sine along the x-axis, and leaves the power in place.")
