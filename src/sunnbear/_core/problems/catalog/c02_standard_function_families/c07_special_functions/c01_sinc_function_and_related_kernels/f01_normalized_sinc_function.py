"""This formula is the normalized sinc function minus its value at the root, ``sinc(x - c) - sinc(n + d)``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import offset_from_root, sinc, sinc_difference


class NormalizedSincFunctionParamConditions(ParamConditionsEnum):
    """`NormalizedSincFunctionParamConditions` holds the conditions on the parameters of `NormalizedSincFunction`."""

    N_IS_NON_NEGATIVE_INTEGER = r"$\param{n}$ is an integer of at least 0"
    D_IS_IN_RANGE = (
        r"$-\frac{1}{2} < \param{d} < \frac{1}{2}$, narrowed to $0 < \param{d} < \frac{1}{2}$ for $\param{n} = 0$"
    )
    INTERVAL_HOLDS_1_ROOT = (
        r"$|\fn{s}(\param{n} + \param{d})| < |\fn{s}(\param{n} + \frac{1}{2})|$ for $\param{n} \ge 1$ and "
        r"$\param{d} > 0$, so that the interval holds 1 root"
    )


class NormalizedSincFunction(Formula):
    """`NormalizedSincFunction` is ``sinc(x - c) - sinc(n + d)``, with ``sinc(x) = sin(pi*x)/(pi*x)``.

    ``sinc`` is 1 at 0, its flat maximum, and has its zeros at the nonzero integers; between them, its lobes alternate
    in sign, and their extrema, close to the half-integers, shrink as ``1/(pi*x)``.

    - ``n`` is the integer at the center of the interval ``[n - 1/2, n + 1/2]``, whose bounds lie close to the extrema
      of the 2 lobes on either side of the zero at ``n``. At ``n = 0`` the interval is ``[0, 1/2]``, from the maximum
      down the main lobe.
    - ``d`` is the root's offset from ``n``, at ``c = 0``: at ``d = 0`` the root is the zero of ``sinc`` at ``n``, and
      otherwise a crossing of the level ``sinc(n + d)``. At ``n = 0``, a small ``d`` puts the root next to the flat
      maximum.

    A pair of ``n`` and ``d`` is valid only when the interval holds 1 root at ``c = 0``.

    The extremum of each lobe lies a little left of the half-integer at its center, so the upper bound ``n + 1/2`` lies
    past the extremum of the lobe right of ``n``. A level between ``sinc(n + 1/2)`` and that extremum is therefore
    crossed twice inside the interval, and such a pair is invalid.

    ``c`` shifts x, so the root lies at ``x = n + d + c``.

    The formula computes ``sinc(r + offset) - sinc(r)`` with `sinc_difference`, where ``r = n + d`` and ``offset = x - c
    - r``; `sinc_difference` adds ``r`` and ``offset`` and subtracts the 2 values of ``sinc`` as double-doubles: next to
    a root close to the maximum, both values are close to 1, and their difference in float64 would lose its leading
    digits.

    References:
        - NIST Digital Library of Mathematical Functions, §4.14, for the definition of the sine.
          https://dlmf.nist.gov/4.14
    """

    number = (2, 7, 1, 1)
    name = "Normalized sinc function"
    stable_id = "s5psz9pt"
    param_names = ("n", "d")
    param_conditions = (NormalizedSincFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float) -> float:
        """Evaluate ``sinc(r + offset) - sinc(r)`` with `sinc_difference`, at ``r = n + d``, ``offset = x - c - r``."""
        r = n + d
        return sinc_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, n: float, d: float) -> tuple[float, float]:
        """Return the interval ``[n - 1/2, n + 1/2]``, and ``[0, 1/2]`` at ``n = 0``."""
        return (max(0.0, n - 0.5), n + 0.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the zeros, and level crossings on both sides of the zeros and next to the maximum.

        - The zeros: ``d = 0`` at the integers ``n`` nearest to 2^(0.5*i), for i from 0 to 12, up to 64. The lobes'
          ratio of heights on the 2 sides of the zero, ``(n + 1/2)/(n - 1/2)``, falls from 3 at ``n = 1`` toward 1 at a
          large ``n``, where the function on the interval is close to a sine.
        - The level crossings on both sides of the zeros: ``d`` from -0.4 to 0.3 in steps of 0.05, at the integers
          ``n`` nearest to 2^(0.5*i), for i from 0 to 8, up to 16; from ``n = 8`` on, the function on the interval
          hardly changes with ``n``. Up to ``d = 0.3``, the level stays below the lobe's value at ``n + 1/2`` at every
          ``n``.
        - The level crossings next to the maximum: ``n = 0``, and ``d`` from 2^-20 to 2^-1.5. The c-range is about
          ``±d``, because a shift by more than ``d`` moves the root, or its mirror image across the maximum, onto the
          lower bound; below ``d = 2^-20``, the c-range is narrower than validation accepts.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 6.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                ),
                summary=(
                    "The root is a zero of the sinc function. Further from the origin, the function on the interval "
                    "gets closer to a sine."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 4.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -0.4, 0.3, 0.05),
                ),
                n_tuples=60,
                summary=(
                    "The root lies at a zero of the sinc function or on the flank of a lobe next to that zero. The "
                    "root stays clear of the extremum right of the zero, so that the interval holds no 2nd root."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("n", 0.0, 0.0, 1.0), ParamAxis("d", -20.0, -1.5, 0.25, ParamNotation.POW2)),
                summary=(
                    "The root lies on the main lobe, from extremely close to its flat maximum to partway down its "
                    "flank. The closer to the maximum, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = NormalizedSincFunctionParamConditions
        if not (n >= 0.0 and n == round(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_NON_NEGATIVE_INTEGER)

        if n == 0.0:
            lowest_d = 0.0
        else:
            lowest_d = -0.5
        if not lowest_d < d < 0.5:
            return ParamTupleValidity.new_invalid(conditions.D_IS_IN_RANGE)
        elif n > 0.0 and d > 0.0 and abs(sinc(n + d)) >= abs(sinc(n + 0.5)):
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_HOLDS_1_ROOT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0, "d": 0.0}, x=2.0, c=0.0, expected=0.0),  # the zero at n
        FormulaTestCase.value(params={"n": 2.0, "d": 0.0}, x=2.25, c=0.25, expected=0.0),  # c moves the root
        # at the zero x = 1, f is -sinc(3/4) = -sqrt(2)/(1.5*pi)
        FormulaTestCase.value(params={"n": 1.0, "d": -0.25}, x=1.0, c=0.0, expected=-math.sqrt(2.0) / (1.5 * math.pi)),
        # the root next to the maximum
        FormulaTestCase.value(params={"n": 0.0, "d": 0.25}, x=0.25, c=0.0, expected=0.0),
        # at the maximum, f is 1 - sinc(1/4) = 1 - 2*sqrt(2)/pi
        FormulaTestCase.value(
            params={"n": 0.0, "d": 0.25}, x=0.0, c=0.0, expected=1.0 - 2.0 * math.sqrt(2.0) / math.pi
        ),
        FormulaTestCase.invalid(params={"n": 0.0, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "d": -0.25}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 0.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.4}),  # the level's 2nd crossing lies inside the interval
        FormulaTestCase.interval_bounds(params={"n": 3.0, "d": 0.0}, expected=(2.5, 3.5)),
        FormulaTestCase.interval_bounds(params={"n": 0.0, "d": 0.25}, expected=(0.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class NormalizedSincFunctionPresentation(FormulaPresentation, formula=NormalizedSincFunction):
    """This class declares what a reader sees of `NormalizedSincFunction`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The integer at the center of the interval, a zero of $\fn{s}$ for $\param{n} \ne 0$.",
        ),
        ParamPresentation("d", latex_symbol="d", meaning=r"The root's offset from $\param{n}$, at $\c = 0$."),
    )
    definitions = (
        (r"\fn{s}(\x)", r"\frac{\sin(\pi \x)}{\pi \x}"),
        (r"\tmp{r}", r"\param{n} + \param{d}"),
    )
    expression = r"\fn{s}(\x - \c) - \fn{s}(\tmp{r})"
    interval = r"\left[\max\left(0, \param{n} - \frac{1}{2}\right), \param{n} + \frac{1}{2}\right]"
    summary = (
        "The normalized sinc function minus a level, with 1 root: at a zero of the sinc function between 2 lobes that "
        "shrink as the reciprocal of x, a crossing of a level on a lobe's flank, or a crossing of a level close to "
        "the flat maximum at 0."
    )
    notes = (
        r"$\fn{s}$ is the normalized sinc function, with its limit $\fn{s}(0) = 1$.",
        root_moves_by_c_note(r"\tmp{r}"),
        offset_from_root_note(r"\tmp{r}"),
        r"The formula adds $\tmp{r}$ and $\Delta$, and subtracts the 2 values of $\fn{s}$, with about 106 bits, so "
        r"that it keeps full precision next to a root close to the flat maximum at 0.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
