"""This formula is the equation ``tan(x) = x`` times ``cos(x)``: ``sin(u) - u*cos(u)`` with ``u = x - c``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import argument_minus_sine


class TanXEqualsXWithoutItsPolesParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `TanXEqualsXWithoutItsPoles`."""

    N_IS_NON_NEGATIVE_INTEGER = r"$\param{n}$ is an integer of at least 0"
    LOWER_BOUND_LIES_BELOW_UPPER_BOUND = r"$\param{a} < 2 \pi \param{n} + \param{d}$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at the 2 bounds, for $\c = 0$"


class TanXEqualsXWithoutItsPoles(Formula):
    """`TanXEqualsXWithoutItsPoles` is ``sin(u) - u*cos(u)`` with ``u = x - c``, on ``[a, 2*pi*n + d]``.

    The equation ``tan(u) = u`` occurs in several problems of physics. For example, its solutions give the extrema of
    ``sin(u)/u``, and the load at which a column buckles when 1 end is clamped and the other is hinged.

    The formula is ``tan(u) - u`` times ``cos(u)``, which removes the poles of ``tan`` and keeps every root.

    f has a triple root at 0, where it is about ``u^3/3``. Its other roots are single roots. They lie next to the odd
    multiples of ``pi/2``, except ``pi/2`` and ``-pi/2``. Between them, f has waves whose height grows as ``abs(u)``.

    The positive roots are also those of the Bessel function of the 1st kind of order 3/2.

    - ``a`` is the lower bound of the interval. The interval contains the triple root when ``a`` is negative, and not
      when ``a`` is positive.
    - ``n`` is a whole number of at least 0: the upper bound lies near ``2*pi*n``.
    - ``d`` is the offset of the upper bound from ``2*pi*n``. At a negative ``d``, the upper bound lies below
      ``2*pi*n``.

    A tuple is valid only when f has opposite signs at the 2 bounds.

    ``c`` shifts x, so every root moves by ``c``.
    """

    number = (2, 14, 8)
    name = "tan(x) = x without its poles"
    stable_id = "ok106srk"
    param_names = ("a", "n", "d")
    param_conditions = (TanXEqualsXWithoutItsPolesParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, n: float, d: float) -> float:
        """Evaluate ``sin(u) - u*cos(u)`` at ``u = x - c``, without cancellation next to the triple root."""
        u = x - c
        if abs(u) < 1.0:
            # Next to 0, sin(u) and u*cos(u) cancel, because both are about u. The formula therefore uses the equal form
            # 2*u*sin(u/2)^2 - (u - sin(u)). Its 2 terms are about u^3/2 and u^3/6, so their difference keeps nearly all
            # digits.
            return 2.0 * u * math.sin(0.5 * u) ** 2 - argument_minus_sine(u)
        else:
            return math.sin(u) - u * math.cos(u)

    def interval_bounds(self, a: float, n: float, d: float) -> tuple[float, float]:
        """Return the interval ``[a, 2*pi*n + d]``."""
        return (a, 2.0 * math.pi * n + d)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the triple root alone, the triple root among others, and the other roots.

        - The triple root alone: ``n = 0``, with ``a`` from -3 to -1 and ``d`` from 2 to 4. This recipe is
          small, because its test problems hardly differ from each other.
        - The triple root among others: ``a`` from -4 to -0.5, ``n`` from 1 to 2^30 and ``d`` from 2 to 4.
        - The other roots: ``a`` from 2^-10 to 4, ``n`` from 1 to 2^20 and ``d`` from -1 to 1.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("a", -3.0, -1.0, 1.0), ParamAxis("n", 0.0, 0.0, 1.0), ParamAxis("d", 2.0, 4.0, 1.0)),
                summary="The interval holds only the root at 0, which is a triple root.",
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("a", -4.0, -0.5, 0.25),
                    ParamAxis("n", 0.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", 2.0, 4.0, 0.25),
                ),
                n_tuples=150,
                summary=(
                    "The interval holds the triple root at 0 and many single roots, on waves that get ever higher."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("a", -10.0, 2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("n", 0.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -1.0, 1.0, 0.25),
                ),
                n_tuples=190,
                summary=(
                    "The interval starts right of the triple root at 0, in some test problems extremely close to it, "
                    "and holds the single roots after it."
                ),
            ),
        )

    def check_param_tuple_validity(self, a: float, n: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = TanXEqualsXWithoutItsPolesParamConditions
        if not (n >= 0.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_NON_NEGATIVE_INTEGER)
        elif not a < 2.0 * math.pi * n + d:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_BELOW_UPPER_BOUND)
        elif not self._has_opposite_signs_at_bounds(a, n, d):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"a": -1.0, "n": 0.0, "d": 3.0}, x=0.0, c=0.0, expected=0.0),  # the triple root
        # next to the triple root, f is about u^3/3
        FormulaTestCase.value(
            params={"a": -1.0, "n": 0.0, "d": 3.0}, x=2.0**-30, c=0.0, expected=2.0**-90 / 3.0, rtol=1e-15, atol=0.0
        ),
        FormulaTestCase.value(params={"a": -1.0, "n": 0.0, "d": 3.0}, x=0.5 * math.pi, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"a": -1.0, "n": 0.0, "d": 3.0}, x=math.pi, c=0.0, expected=math.pi),
        FormulaTestCase.value(params={"a": -1.0, "n": 0.0, "d": 3.0}, x=-math.pi, c=0.0, expected=-math.pi),
        FormulaTestCase.value(
            params={"a": -1.0, "n": 0.0, "d": 3.0}, x=0.0, c=math.pi, expected=-math.pi
        ),  # c shifts the function
        FormulaTestCase.invalid(params={"a": -1.0, "n": -1.0, "d": 3.0}),
        FormulaTestCase.invalid(params={"a": -1.0, "n": 0.5, "d": 3.0}),
        FormulaTestCase.invalid(params={"a": 4.0, "n": 0.0, "d": 3.0}),  # a above the upper bound
        FormulaTestCase.invalid(params={"a": 1.0, "n": 0.0, "d": 3.0}),  # f is positive at both bounds
        FormulaTestCase.interval_bounds(params={"a": -1.0, "n": 1.0, "d": 3.0}, expected=(-1.0, 2.0 * math.pi + 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TanXEqualsXWithoutItsPolesPresentation(FormulaPresentation, formula=TanXEqualsXWithoutItsPoles):
    """This class declares what a reader sees of `TanXEqualsXWithoutItsPoles`."""

    param_presentations = (
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning=(
                "The lower bound of the interval. The interval contains the triple root at 0 only when this bound is "
                "negative."
            ),
        ),
        ParamPresentation(
            "n", latex_symbol="n", meaning=r"A whole number: the upper bound lies near $2 \pi \param{n}$."
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=r"The offset of the upper bound from $2 \pi \param{n}$, which can be negative.",
        ),
    )
    definitions = ((r"\fn{F}(\x)", r"\sin(\x) - \x \cos(\x)"),)
    expression = r"\fn{F}(\x - \c)"
    interval = r"[\param{a}, 2 \pi \param{n} + \param{d}]"
    summary = (
        r"The equation $\tan(\x) = \x$ of many physics textbooks, without the poles of the tangent. The function has a "
        r"triple root at $\x = \c$, where it is flat, and single roots on waves that get ever higher."
    )
    notes = (
        r"The formula is $\tan(\x) - \x$ times $\cos(\x)$, which removes the poles and keeps every root. The equation "
        r"gives, for example, the extrema of $\frac{\sin(\x)}{\x}$, and the load at which a column buckles when 1 end "
        r"is clamped and the other is hinged.",
        r"At $\c = 0$, the triple root lies at 0, and the positive roots are those of the Bessel function of the 1st "
        r"kind of order $\frac{3}{2}$. The further out a single root, the closer it lies to an odd multiple of "
        r"$\frac{\pi}{2}$.",
        every_root_moves_by_c_note(),
        r"Next to its triple root, $\fn{F}(\x)$ is computed as $$2 \x \sin^2\left(\frac{\x}{2}\right) - (\x - "
        r"\sin(\x)),$$ with $\x - \sin(\x)$ from its Taylor series, so that the function keeps full precision there. "
        r"The 2 terms of $\sin(\x) - \x \cos(\x)$ would cancel.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
