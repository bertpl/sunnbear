"""This formula is the modified Bessel function of the 2nd kind, minus its value at the root: ``K_nu(y) - K_nu(r)``."""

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
    bessel_kv,
    bessel_kv_difference,
)

# `_HIGHEST_ORDER` is the largest order for which `bessel_kv` is verified; above it, `bessel_kv` returns NaN.
_HIGHEST_ORDER = 100.0
# Some solvers square the function's values. `_HIGHEST_ABS_FUNCTION_VALUE` is therefore the square root of
# ``10^HIGHEST_N_DECADES_OF_FUNCTION_VALUES``. `_LOWEST_LEVEL`, its inverse, is the lowest allowed value of ``K_nu(r)``,
# the level that the formula subtracts.
_HIGHEST_ABS_FUNCTION_VALUE = 10.0 ** (0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)
_LOWEST_LEVEL = 10.0 ** (-0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)
# These 2 constants limit a test problem's c-range, the range of ``c`` in the benchmark:
# - over the c-range, the function keeps more than the fraction `_MIN_ENDPOINT_VALUE_RATIO` of its value at ``c = 0``,
#   at both bounds of the interval;
# - the c-range has 2 sides, below and above ``c = 0``, and the wider side is at most ``2^_MAX_LOG2_SIDE_RATIO`` times
#   as wide as the narrower one.
#
# Both constants repeat those of the c-range calibration, the benchmark's step that determines each test problem's
# c-range, because a formula imports nothing from the benchmark; a test checks that the values are equal.
_MIN_ENDPOINT_VALUE_RATIO = 0.1
_MAX_LOG2_SIDE_RATIO = 10


class ModifiedBesselFunctionOfTheSecondKind(Formula):
    """`ModifiedBesselFunctionOfTheSecondKind` is ``K_nu(y) - K_nu(r)`` on ``[a, b]``.

    ``K_nu`` is the modified Bessel function of the 2nd kind of the real order ``nu``. ``K_nu`` always decreases: next
    to its pole at 0 it is about ``Gamma(nu)/2*(2/y)^nu``, or ``-log(y)`` for ``nu = 0``, and for a large ``y`` it falls
    to 0 as ``sqrt(pi/(2*y))*exp(-y)``.

    - ``nu`` is the order, from 0 to 100. The higher it is, the steeper the pole.
    - ``r`` is the root at ``c = 0``.
    - ``a`` is the lower bound of the interval, and so its distance from the pole.
    - ``b`` is the upper bound of the interval.

    ``c`` moves the root to ``x = r + c``. ``y`` is x, shifted for ``c <= 0`` and stretched about 0 for ``c > 0``, so
    that the pole at 0 never moves into the interval; `shifted_or_stretched_position_and_offsets` computes ``y``.

    The function is largest at the lower bound, next to the pole. For ``c > 0``, ``y`` at the lower bound is smaller
    than ``a``, so it lies closer to the pole. The parameter conditions therefore limit ``K_nu(y)`` at the lower bound
    for every ``c`` of the c-range, the range of ``c`` in the benchmark. They use the upper limit on ``c`` that
    `_upper_limit_on_c_max` returns.

    `bessel_kv_difference` computes the difference, with full precision next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §10.25 for the definition, and §10.30 for the behavior next
          to 0. https://dlmf.nist.gov/10.25
    """

    number = (2, 7, 6, 4)
    name = "Modified Bessel function of the 2nd kind"
    stable_id = "p9rneq62"
    param_names = ("nu", "r", "a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, r: float, a: float, b: float) -> float:
        """Evaluate ``K_nu(y) - K_nu(r)``."""
        y, _, u = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        return bessel_kv_difference(nu, y, u, r)

    def interval_bounds(self, nu: float, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 2 recipes: roots next to the pole, and roots on the exponential decay.

        - Next to the pole: ``r`` from 2^-10 to 1, ``a`` from 2^-20 to 1/2, and ``b`` from 2 to 2^20.
        - On the decay: ``r`` from 2 to 2^8, ``a`` from 2^-4 to 2^4, and ``b`` from 2^5 to 2^30.

        In both, ``nu`` runs from 0 to 50. It goes no higher, because the difficulty hardly rises beyond an order of
        about 40.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", 0.0, 50.0, 1.0),
                    ParamAxis("r", -10.0, 0.0, 0.1, ParamNotation.POW2),
                    ParamAxis("a", -20.0, -1.0, 0.1, ParamNotation.POW2),
                    ParamAxis("b", 1.0, 20.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=400,
                summary=(
                    "The root lies close to the pole at 0, and the function is nearly flat right of it. The wider the "
                    "interval, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("nu", 0.0, 50.0, 1.0),
                    ParamAxis("r", 1.0, 8.0, 0.1, ParamNotation.POW2),
                    ParamAxis("a", -4.0, 4.0, 0.1, ParamNotation.POW2),
                    ParamAxis("b", 5.0, 30.0, 0.1, ParamNotation.POW2),
                ),
                n_tuples=270,
                summary=(
                    "The root lies on the exponential decay, up to where the function is extremely small. The wider "
                    "the interval, the harder the test problems."
                ),
            ),
        )

    def is_param_tuple_valid(self, nu: float, r: float, a: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (0.0 <= nu <= _HIGHEST_ORDER and 0.0 < a < r < b):
            return False
        else:
            # this is y at the lower bound for the upper limit on c; every lower c gives a higher y there
            lowest_y, _, _ = shifted_or_stretched_position_and_offsets(
                a, self._upper_limit_on_c_max(nu, r, a, b), r, math.inf
            )
            return bessel_kv(nu, lowest_y) <= _HIGHEST_ABS_FUNCTION_VALUE and bessel_kv(nu, r) >= _LOWEST_LEVEL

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
        # c = 1 stretches x about 0 by the factor 1/2, so x = 8 is y = 4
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
        FormulaTestCase.invalid(params={"nu": 50.0, "r": 1.0, "a": 2.0**-10, "b": 8.0}),  # K_nu(a) is too large
        FormulaTestCase.invalid(
            params={"nu": 50.0, "r": 1.0, "a": 0.25, "b": 8.0}
        ),  # K_nu gets too large at the lower bound for a high c
        FormulaTestCase.invalid(params={"nu": 0.5, "r": 350.0, "a": 0.25, "b": 512.0}),  # K_nu is too small at the root
        FormulaTestCase.interval_bounds(params={"nu": 0.5, "r": 1.0, "a": 0.25, "b": 8.0}, expected=(0.25, 8.0)),
    )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _upper_limit_on_c_max(nu: float, r: float, a: float, b: float) -> float:
        """Return a value that the highest ``c`` of the test problem's c-range never exceeds.

        Each of 2 properties of the c-range gives a limit, and the result is the lower one:

        - The root stays below the upper bound, so ``c < b - r``.
        - The positive side of the c-range is at most ``2^_MAX_LOG2_SIDE_RATIO`` times as wide as the negative side. For
          a negative ``c``, ``y = a - c`` at the lower bound, so the width of the negative side is the highest value of
          this ``y``, minus ``a``. Over the c-range, this ``y`` stays:

          - below ``r``, because the function keeps its sign at the lower bound;
          - below ``a*10^(1/nu)``, because the function keeps more than a tenth of its value at ``c = 0``. From this
            ``y`` on, ``K_nu`` is at most a tenth of ``K_nu(a)``, because ``y^nu*K_nu(y)`` decreases with ``y`` (DLMF
            10.29.4), and subtracting ``K_nu(r)`` only lowers that fraction. The base 10 is the inverse of
            `_MIN_ENDPOINT_VALUE_RATIO`.
        """
        # the 2 limits on y are compared through their logarithms, because 10^(1/nu) is undefined for nu = 0 and
        # overflows for a small nu
        n_decades = -math.log10(_MIN_ENDPOINT_VALUE_RATIO)
        if nu * (math.log10(r) - math.log10(a)) <= n_decades:
            highest_y_at_lower_bound = r
        else:
            highest_y_at_lower_bound = a * 10.0 ** (n_decades / nu)
        return min(b - r, 2.0**_MAX_LOG2_SIDE_RATIO * (highest_y_at_lower_bound - a))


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
    definitions = (
        (r"\fn{F_r}(\x)", r"K_{\param{nu}}(\x) - K_{\param{nu}}(\param{r})"),
        (r"\tmp{y}", HALF_LINE_POSITION_LATEX),
        (r"\tmp{u}", r"\tmp{y} - \param{r}"),
    )
    expression = r"\fn{F_r}(\tmp{y})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The modified Bessel function of the 2nd kind of a real order, minus a level, with 1 root. The function falls "
        "from its pole at 0, more steeply for a higher order, and then goes to 0 like an exponential, so its tail is "
        "nearly flat."
    )
    notes = (
        r"$K_{\param{nu}}$ is the modified Bessel function of the 2nd kind of order $\param{nu}$. Next to 0, it is "
        r"about $\frac{\Gamma(\param{nu})}{2} \left(\frac{2}{\x}\right)^{\param{nu}}$, or $-\ln(\x)$ for "
        r"$\param{nu} = 0$, and for a large $\x$ about $\sqrt{\frac{\pi}{2 \x}} e^{-\x}$.",
        shifts_or_stretches_x_note(),
        root_moves_by_c_note(r"\param{r}"),
        r"Next to the root, $\fn{F_r}(\tmp{y})$ is computed as the Taylor series of $K_{\param{nu}}$ in powers of "
        r"$\tmp{u}$, without its constant term, so that the difference keeps full precision there.",
        shifted_or_stretched_position_and_offsets_note(),
        r"$f$ is largest at the lower bound, for the highest $\c$, where $\tmp{y}$ is closest to the pole. The "
        r"condition on $K_{\param{nu}}(\tmp{y})$ at the lower bound is therefore checked at $$\c = "
        r"\min\left(\param{b} - \param{r}, 2^{10} \left("
        r"\min\left(\param{r}, 10^{1 / \param{nu}} \param{a}\right) - \param{a}\right)\right),$$ which no $\c$ of the "
        r"benchmark exceeds. For $\param{nu} = 0$, $10^{1 / \param{nu}}$ counts as infinite.",
        r"The first of these 2 limits on $\c$, $\param{b} - \param{r}$, holds because the root stays below the upper "
        r"bound. The second holds because the highest $\c$ is at most $2^{10}$ times the magnitude of the lowest $\c$, "
        r"which is negative. That magnitude is less than $\min\left(\param{r}, 10^{1 / \param{nu}} \param{a}\right) - "
        r"\param{a}$, because $f$ keeps its sign and more than a tenth of its value at the lower bound.",
        r"The recipes take no order above 50, because the difficulty of the test problems hardly rises beyond an order "
        "of about 40.",
    )
    param_conditions = (
        r"$0 \le \param{nu} \le 100$",
        r"$0 < \param{a} < \param{r} < \param{b}$, so that the root lies inside the interval, and the pole outside it",
        r"$K_{\param{nu}}(\tmp{y}) \le 10^{150}$ at the lower bound for every $\c$ of the benchmark, and "
        r"$K_{\param{nu}}(\param{r}) \ge 10^{-150}$, because some solvers square the function's values",
    )
    effect_of_c = ShiftsOrStretchesX()
