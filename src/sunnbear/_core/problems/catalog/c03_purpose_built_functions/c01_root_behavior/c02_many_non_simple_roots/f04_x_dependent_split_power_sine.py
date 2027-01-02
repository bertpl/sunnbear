"""This formula is the split power of ``g = sin(0.5*pi*n*x - c)``, with 2 powers that change along the interval."""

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
from sunnbear._core.utils.math_functions import split_power, tiny_linear_term

from .helpers import is_valid_root_count

# At the upper bound and ``n`` = 3, 7, 11, …, ``g`` is negative and ``abs(f)`` is ``cos(c)^exp(s)``. When
# ``exp(s)`` is large, that value falls quickly as ``abs(c)`` grows, so the c-range narrows as ``s`` grows. The limit
# on ``s`` keeps that range wide enough to sample ``c``.
_HIGHEST_S = 10.0


class XDependentSplitPowerSineParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `XDependentSplitPowerSine`."""

    N_IS_ODD_AND_AT_LEAST_3 = r"$\param{n}$ is an odd integer of at least 3"
    S_IS_IN_RANGE = (
        r"$0 < \param{s} \le 10$, so that the range of $\c$ stays wide enough: at the upper bound and $\param{n}$ = 3, "
        r"7, 11, …, $|f|$ is $\cos(\c)^{e^{\param{s}}}$, which falls quickly as $|\c|$ grows when $e^{\param{s}}$ is "
        "large"
    )


class XDependentSplitPowerSine(Formula):
    """`XDependentSplitPowerSine` is the `split_power` of ``g`` with the powers ``h(x)`` and ``1/h(x)``, on ``[-1, 1]``.

    ``g`` is ``sin(0.5*pi*n*x - c)`` and ``h(x)`` is ``exp(s*x)``. Where ``g`` is negative, the power is ``h(x)``; where
    ``g`` is positive, it is ``1/h(x)``.

    ``h(x)`` runs from ``exp(-s)`` at the lower bound, through 1 at ``x = 0``, to ``exp(s)`` at the upper bound. So each
    root has a steep side and a flat side:

    - left of ``x = 0``, the side where ``g`` is negative is steep, and the side where ``g`` is positive is flat;
    - right of ``x = 0``, the 2 sides are the other way around;
    - a root at ``x = 0`` is simple, because both powers are 1 there.

    ``n`` is the number of roots in the interval, an odd whole number of at least 3. ``s`` sets how fast the powers
    change along the interval, any value above 0 and at most `_HIGHEST_S`.

    The function adds the linear term ``TINY_LINEAR_TERM_SLOPE*g``, which keeps it from being exactly 0 next to the flat
    side of a root, where a large power of ``abs(g)`` underflows, as `SignedPower1` explains for the same term.

    ``c`` is the phase of the sine, and the powers do not depend on ``c``, so ``c`` moves the roots, but not the powers
    at each x-value.
    """

    number = (3, 1, 2, 4)
    name = "X-dependent split power - sine"
    stable_id = "ajtpeii7"
    param_names = ("n", "s")
    param_conditions = (XDependentSplitPowerSineParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, s: float) -> float:
        """Evaluate the split power of ``g`` with the powers ``h(x)`` and ``1/h(x)``, plus the tiny linear term."""
        g = math.sin(0.5 * math.pi * n * x - c)
        h = math.exp(s * x)
        return split_power(g, p_neg=h, p_pos=1.0 / h) + tiny_linear_term(g)

    def interval_bounds(self, n: float, s: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: 1 of few roots, and 1 of many roots.

        - Each recipe holds both ``n`` = 3, 7, 11, … and ``n`` = 5, 9, 13, …, because with few roots,
          ``n`` = 3, 7, 11, … gives harder test problems.
        - ``n`` stops at about 1000, as in the recipes of `XDependentSignedPowerSine`, so that the 2 formulas cover
          the same root counts.
        - ``s`` goes up to `_HIGHEST_S`, because the test problems at a large ``s`` lie farthest from the rest of the
          catalog. At ``n`` = 5, 9, 13, …, the c-range stays wide even there: ``g`` is positive at the upper bound and
          takes the power ``exp(-s)``.
        - In the recipe of few roots, ``s`` runs from ``10^-3`` to 10, spaced evenly on a log scale, because each
          decade of ``s`` holds test problems of a different difficulty. At ``s = 10^-3``, the powers are nearly 1
          everywhere and the function is nearly a plain sine.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("n", 3.0, 31.0, 2.0), ParamAxis("s", -3.0, 1.0, 0.025, ParamNotation.POW10)),
                n_tuples=400,
                summary=(
                    "Few roots, from nearly those of a plain sine to ones with an extremely steep and an extremely "
                    "flat side. The difficulty rises with that contrast, and falls again toward the strongest "
                    "contrasts."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 5.0, 10.0, 0.25, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("s", 0.2, 10.0, 0.2),
                ),
                n_tuples=100,
                summary=(
                    "Many roots, up to over 1000, with a slight to extreme contrast between their steep side and their "
                    "flat side. The difficulty rises with that contrast, and levels off toward the strongest "
                    "contrasts."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, s: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = XDependentSplitPowerSineParamConditions
        if not is_valid_root_count(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_ODD_AND_AT_LEAST_3)
        elif not 0.0 < s <= _HIGHEST_S:
            return ParamTupleValidity.new_invalid(conditions.S_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # at x = 0 both powers are 1, so f is g: sin(pi/6) = 1/2 at c = -pi/6
        FormulaTestCase.value(params={"n": 3.0, "s": 2.0}, x=0.0, c=-math.pi / 6.0, expected=0.5, rtol=1e-14),
        # at s = ln(2) and the upper bound, g = sin(11*pi/6) = -1/2 at c = -pi/3 takes the power h(1) = 2
        FormulaTestCase.value(
            params={"n": 3.0, "s": math.log(2.0)}, x=1.0, c=-math.pi / 3.0, expected=-0.25, rtol=1e-14
        ),
        # and g = sin(4*pi/3) = -sqrt(3)/2 at c = pi/6 also takes the power 2 there
        FormulaTestCase.value(
            params={"n": 3.0, "s": math.log(2.0)}, x=1.0, c=math.pi / 6.0, expected=-0.75, rtol=1e-14
        ),
        # at the lower bound, g = sin(pi/6) = 1/2 at c = pi/3 takes the power 1/h(-1) = 2
        FormulaTestCase.value(
            params={"n": 3.0, "s": math.log(2.0)}, x=-1.0, c=math.pi / 3.0, expected=0.25, rtol=1e-14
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
class XDependentSplitPowerSinePresentation(FormulaPresentation, formula=XDependentSplitPowerSine):
    """This class declares what a reader sees of `XDependentSplitPowerSine`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n", meaning="The number of roots in the interval."),
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=r"How fast the powers $\fn{h}(\x)$ and $1 / \fn{h}(\x)$ change along the interval.",
        ),
    )
    definitions = (
        (r"\fn{h}(\x)", r"e^{\param{s} \x}"),
        (r"\tmp{g}", r"\sin\left(\frac{\pi}{2} \param{n} \x - \c\right)"),
    )
    expression = r"\splitpower{\tmp{g}}{\fn{h}(\x)}{1 / \fn{h}(\x)} + \tinylinearterm{\tmp{g}}"
    interval = "[-1, 1]"
    summary = (
        "A sine whose negative and positive half-waves are raised to 2 powers that change along the interval, each the "
        "reciprocal of the other: each root has a steep side and a flat side, which swap places in the middle of the "
        "interval."
    )
    notes = (
        r"The power $\fn{h}(\x)$ runs from $e^{-\param{s}}$ at the lower bound, through 1 at $\x = 0$, to "
        r"$e^{\param{s}}$ at the upper bound.",
        r"Left of $\x = 0$, the side of a root where $\tmp{g}$ is negative is steep, and the side where $\tmp{g}$ is "
        r"positive is flat. Right of $\x = 0$, the 2 sides are the other way around.",
        r"With up to about 30 roots, the test problems at $\param{n}$ = 3, 7, 11, … are harder than at $\param{n}$ = "
        "5, 9, 13, …. With many roots, that difference disappears.",
        r"At $\param{n}$ = 3, 7, 11, … and every $\c \ne 0$, bisection's first probe, at $\x = 0$, keeps the half of "
        "the interval that does not hold the middle root. So bisection never ends at the middle root, where both "
        "powers are about 1 and the root is like that of a plain sine.",
        r"Next to the flat side of a root, a large power of $|\tmp{g}|$ underflows to 0, so the function is "
        r"$\tinylinearterm{\tmp{g}}$ alone there.",
        r"A negative $\param{s}$ would exchange the powers of the negative and the positive half-waves and give test "
        r"problems of about the same difficulty, so $\param{s}$ is positive.",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the sine along the x-axis, and leaves the powers in place.")
