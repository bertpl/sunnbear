"""This formula is the modified Bessel function of the 2nd kind, minus its value at the root: ``K_nu(u) - K_nu(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    HALF_LINE_POSITION_LATEX,
    shifted_or_stretched_position_and_offsets,
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
)
from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    bessel_kv,
    bessel_kv_difference,
)

# `_HIGHEST_ORDER` is the largest order for which `bessel_kv` is verified; above it, `bessel_kv` returns NaN.
_HIGHEST_ORDER = 100.0
# For a root closer to the pole at 0 than this, the range of c is too narrow for a valid test problem.
_LOWEST_R = 2.0**-20


class ModifiedBesselFunctionOfTheSecondKindParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `ModifiedBesselFunctionOfTheSecondKind`."""

    NU_IS_IN_VERIFIED_RANGE = (
        r"$0 \le \param{nu} \le 100$, because the computation of $K_{\param{nu}}$ is verified only up to order 100"
    )
    ROOT_IS_INSIDE_AND_POLE_OUTSIDE_INTERVAL = (
        r"$0 < \param{a} < \param{r} < \param{b}$, so that the root lies inside the interval, and the pole outside it"
    )
    ROOT_IS_AWAY_FROM_POLE = (
        r"$\param{r} \ge 2^{-20}$, so that the root lies away from the pole at 0, and the lower bound fits "
        f"between them, {c_range_too_narrow_reason()}"
    )
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$K_{\param{nu}}(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )
    VALUE_AT_LOWER_BOUND_IS_WITHIN_LIMIT = (
        r"$f \le 10^{150}$ at the lower bound, for $\c = 0$, so that $f$ stays far from overflow"
    )


class ModifiedBesselFunctionOfTheSecondKind(Formula):
    """`ModifiedBesselFunctionOfTheSecondKind` is ``K_nu(u) - K_nu(r)`` on ``[a, b]``.

    ``K_nu`` is the modified Bessel function of the 2nd kind of the real order ``nu``. ``K_nu`` always decreases: next
    to its pole at 0 it is about ``Gamma(nu)/2*(2/u)^nu``, or ``-log(u)`` for ``nu = 0``, and for a large ``u`` it falls
    to 0 as ``sqrt(pi/(2*u))*exp(-u)``.

    - ``nu`` is the order, from 0 to 100. The higher it is, the steeper the pole.
    - ``r`` is the root at ``c = 0``, and so its distance from the pole. It is at least 2^-20.
    - ``a`` is the lower bound of the interval, and so its distance from the pole.
    - ``b`` is the upper bound of the interval.

    Right of the root, ``abs(f)`` is at most ``K_nu(r)``. A tuple is valid only when that value is at least
    `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`, so that f does not underflow to 0 there, and when the function is at most
    `HIGHEST_ABS_FUNCTION_VALUE` at the lower bound.

    ``c`` moves the root to ``x = r + c``. ``u`` is x, shifted for ``c <= 0`` and stretched about 0 for ``c > 0``, so
    that the pole at 0 never moves into the interval; `shifted_or_stretched_position_and_offsets` computes ``u``.

    `bessel_kv_difference` computes the difference, with full precision next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §10.25 for the definition, and §10.30 for the behavior next
          to 0. https://dlmf.nist.gov/10.25
    """

    number = (2, 7, 6, 4)
    name = "Modified Bessel function of the 2nd kind"
    stable_id = "p9rneq62"
    param_names = ("nu", "r", "a", "b")
    param_conditions = (ModifiedBesselFunctionOfTheSecondKindParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, r: float, a: float, b: float) -> float:
        """Evaluate ``K_nu(u) - K_nu(r)``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        return bessel_kv_difference(nu, u, offset, r)

    def interval_bounds(self, nu: float, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: roots next to the pole, at a low and at a high order, and roots further from the pole.

        - Next to the pole, a low order: ``nu`` from 0 to 20, ``r`` from 2^-20 to 1, ``a`` from 2^-30 to 1/2, and ``b``
          from 2 to 2^40.
        - Next to the pole, a high order: ``nu`` from 21 to 50, ``r`` from 2^-10 to 1, ``a`` from 2^-10 to 1/2, and
          ``b`` from 2 to 2^40.
        - Further from the pole: ``nu`` from 0 to 100, ``r`` from 2 to 2^8, ``a`` from 2^-4 to 2^4, and ``b`` from
          2^5 to 2^40. ``r`` stops at 2^8, because a larger ``r`` hardly changes the difficulty.

        At a low order, ``a`` goes no lower than 2^-30. Below that, candidate validation finds a c-range only for the
        lowest orders, because a negative ``c`` shifts x, and so close to the pole even a tiny shift changes the value
        at the lower bound by a large factor.

        At a high order, ``a`` goes no lower than 2^-10, because the function rises so steeply toward the pole that
        ``abs(f)`` at the lower bound soon exceeds `HIGHEST_ABS_FUNCTION_VALUE`, and such tuples are invalid.

        For the same reason, ``nu`` goes no higher than 50 in the high-order recipe. Every recipe still holds some
        invalid tuples for that reason.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("nu", 0.0, 20.0, 0.5),
                    ParamAxis("r", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", -30.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 1.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=260,
                summary=(
                    "The order is at most 20. The root lies close to the pole at 0, up to extremely close, and the "
                    "function is nearly flat right of the root. The wider the interval, the harder the test problems. "
                    "A lower bound even closer to the pole gives valid test problems only at the lowest orders."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("nu", 21.0, 50.0, 1.0),
                    ParamAxis("r", -10.0, 0.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", -10.0, -1.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", 1.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=230,
                summary=(
                    "The order is at least 21, so the pole at 0 is steep, and the root lies close to it. The function "
                    "is nearly flat right of the root. The wider the interval, the harder the test problems. At a much "
                    "higher order, or closer to the pole, the function is too large at the lower bound."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("nu", 0.0, 100.0, 1.0),
                    ParamAxis("r", 1.0, 8.0, 0.1, ParamNotation.POW2),
                    ParamAxis("a", -4.0, 4.0, 0.1, ParamNotation.POW2),
                    ParamAxis("b", 5.0, 40.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=340,
                summary=(
                    "The root lies further from the pole. At a low order, it lies on the exponential decay, up to "
                    "where the function is extremely small. The wider the interval, the harder the test problems. A "
                    "root even further out hardly changes the difficulty."
                ),
            ),
        )

    def check_param_tuple_validity(self, nu: float, r: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ModifiedBesselFunctionOfTheSecondKindParamConditions
        if not 0.0 <= nu <= _HIGHEST_ORDER:
            return ParamTupleValidity.new_invalid(conditions.NU_IS_IN_VERIFIED_RANGE)
        elif not 0.0 < a < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_AND_POLE_OUTSIDE_INTERVAL)
        elif not r >= _LOWEST_R:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_POLE)
        elif not bessel_kv(nu, r) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        elif not self.parametrized_fun(a, 0.0, nu, r, a, b) <= HIGHEST_ABS_FUNCTION_VALUE:
            return ParamTupleValidity.new_invalid(conditions.VALUE_AT_LOWER_BOUND_IS_WITHIN_LIMIT)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # K_(1/2)(x) = sqrt(pi/(2*x))*exp(-x)
        FormulaTestCase.value(params={"nu": 0.5, "r": 1.0, "a": 0.25, "b": 8.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"nu": 0.5, "r": 1.0, "a": 0.25, "b": 8.0},
            x=0.25,
            c=0.0,
            expected=math.sqrt(0.5 * math.pi) * (2.0 * math.exp(-0.25) - math.exp(-1.0)),
            rtol=1e-14,
        ),
        FormulaTestCase.value(
            params={"nu": 0.5, "r": 1.0, "a": 0.25, "b": 8.0},
            x=4.0,
            c=0.0,
            expected=math.sqrt(0.5 * math.pi) * (0.5 * math.exp(-4.0) - math.exp(-1.0)),
            rtol=1e-14,
        ),
        # c = 1 stretches x about 0 by the factor 1/2, so x = 8 is u = 4
        FormulaTestCase.value(params={"nu": 0.5, "r": 1.0, "a": 0.25, "b": 8.0}, x=2.0, c=1.0, expected=0.0),
        FormulaTestCase.value(
            params={"nu": 0.5, "r": 1.0, "a": 0.25, "b": 8.0},
            x=8.0,
            c=1.0,
            expected=math.sqrt(0.5 * math.pi) * (0.5 * math.exp(-4.0) - math.exp(-1.0)),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"nu": -0.5, "r": 1.0, "a": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"nu": 100.5, "r": 1.0, "a": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"nu": 0.5, "r": 1.0, "a": 0.0, "b": 8.0}),  # the lower bound on the pole
        FormulaTestCase.invalid(params={"nu": 0.5, "r": 0.25, "a": 0.25, "b": 8.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"nu": 0.5, "r": 8.0, "a": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"nu": 0.5, "r": 2.0**-21, "a": 2.0**-22, "b": 8.0}),  # too close to the pole
        FormulaTestCase.invalid(params={"nu": 0.5, "r": 700.0, "a": 0.25, "b": 1024.0}),  # K_nu(r) is too small
        FormulaTestCase.invalid(params={"nu": 75.0, "r": 1.0, "a": 0.25, "b": 8.0}),  # f is too large at a
        FormulaTestCase.interval_bounds(params={"nu": 0.5, "r": 1.0, "a": 0.25, "b": 8.0}, expected=(0.25, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedBesselFunctionOfTheSecondKindPresentation(
    FormulaPresentation, formula=ModifiedBesselFunctionOfTheSecondKind
):
    """This class declares what a reader sees of `ModifiedBesselFunctionOfTheSecondKind`."""

    param_presentations = (
        ParamPresentation(
            "nu",
            latex_symbol=r"\nu",
            meaning=r"The order of $K_{\param{nu}}$. The higher it is, the steeper the function's pole at 0.",
        ),
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning="The lower bound of the interval, which is also its distance from the pole at 0.",
        ),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = ((r"\tmp{u}", HALF_LINE_POSITION_LATEX),)
    expression = r"K_{\param{nu}}(\tmp{u}) - K_{\param{nu}}(\param{r})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The modified Bessel function of the 2nd kind of a real order, minus a level, with 1 root. The function falls "
        "from its pole at 0, more steeply for a higher order, and then goes to 0 like an exponential, so its tail is "
        "nearly flat."
    )
    notes = (
        r"$K_{\param{nu}}$ is the modified Bessel function of the 2nd kind of order $\param{nu}$. Next to 0, it is "
        r"about $\frac{\Gamma(\param{nu})}{2} \left(\frac{2}{\x}\right)^{\param{nu}}$, or $-\ln(\x)$ for $\param{nu} = "
        r"0$, and for a large $\x$ about $\sqrt{\frac{\pi}{2 \x}} e^{-\x}$.",
        shifts_or_stretches_x_note(),
        root_moves_by_c_note(r"\param{r}"),
        shifted_or_stretched_position_and_offsets_note(),
        r"Next to the root, $f$ is computed as the Taylor series of $K_{\param{nu}}$ in powers of $\Delta$, without "
        r"its constant term, so that it keeps full precision there.",
    )
    effect_of_c = ShiftsOrStretchesX()
