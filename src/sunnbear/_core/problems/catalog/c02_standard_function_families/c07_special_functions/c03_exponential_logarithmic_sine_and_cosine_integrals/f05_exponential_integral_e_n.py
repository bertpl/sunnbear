"""This formula is the exponential integral of an integer order minus its value at the root, ``E_n(u) - E_n(r)``."""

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
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import (
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    exponential_integral_e_n,
    exponential_integral_e_n_difference,
)

# `_HIGHEST_ORDER` is the largest order for which `exponential_integral_e_n_difference` is verified.
_HIGHEST_ORDER = 32.0


class ExponentialIntegralEnParamConditions(ParamConditionsEnum):
    """`ExponentialIntegralEnParamConditions` holds the conditions on the parameters of `ExponentialIntegralEn`."""

    N_IS_INTEGER_IN_RANGE = (
        r"$\param{n}$ is an integer from 1 to 32, because at a much higher order, the computation of $f$ would lose "
        r"accuracy next to the root"
    )
    A_IS_NOT_NEGATIVE_AND_ROOT_IS_INSIDE_INTERVAL = (
        r"$0 \le \param{a} < \param{r} < \param{b}$, so that the root lies inside the interval"
    )
    AT_N_1_A_IS_POSITIVE = r"$\param{a} > 0$ for $\param{n} = 1$, because $E_1$ is infinite at 0"
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$E_{\param{n}}(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )


class ExponentialIntegralEn(Formula):
    """`ExponentialIntegralEn` is ``E_n(u) - E_n(r)`` on ``[a, b]``, with ``u`` equal to x, shifted or stretched.

    ``E_n(x)`` is the integral of ``exp(-x*t)/t^n`` over ``t`` from 1 to infinity. It is positive and always decreases.
    For a large ``x``, it falls to 0 about as ``exp(-x)/(x + n)``, so the order hardly matters there. Next to 0, the
    order decides how ``E_n`` behaves:

    - ``E_1`` goes to infinity, about as ``-gamma - log(x)``, with ``gamma`` Euler's constant;
    - ``E_2`` is 1 at 0, with an infinite slope;
    - from ``n = 3`` on, ``E_n`` is ``1/(n - 1)`` at 0, and its slope ``-1/(n - 2)`` is finite.

    The parameters set the order, the root and the interval:

    - ``n`` is the order, an integer from 1 to `_HIGHEST_ORDER`.
    - ``r`` is the root at ``c = 0``. Right of the root, ``abs(f)`` is at most ``E_n(r)``. A tuple is valid only when
      that value is at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`, so that f does not underflow to 0 there.
    - ``a`` is the lower bound of the interval. It can be 0 from ``n = 2`` on.
    - ``b`` is the upper bound of the interval.

    ``c`` moves the root to ``x = r + c``. ``u`` is x, shifted for ``c <= 0`` and stretched about 0 for ``c > 0``, so
    that the end of the domain at 0 never moves into the interval; `shifted_or_stretched_position_and_offsets` computes
    ``u``.

    `exponential_integral_e_n_difference` computes the difference, with full precision next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §8.19. https://dlmf.nist.gov/8.19
    """

    number = (2, 7, 3, 5)
    name = "Exponential integral E_n"
    stable_id = "ptgxr0d3"
    param_names = ("n", "r", "a", "b")
    param_conditions = (ExponentialIntegralEnParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, a: float, b: float) -> float:
        """Evaluate ``E_n(u) - E_n(r)``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        return exponential_integral_e_n_difference(int(n), u, offset, r)

    def interval_bounds(self, n: float, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: E_1 next to its singularity, higher orders next to 0, and roots on the decay and the tail.

        - ``E_1`` next to its singularity: ``r`` from 2^-20 to 1/2, ``a`` from 2^-40 to 1/4, and ``b`` from 1 to 2^40.
        - Higher orders next to 0: ``n`` from 2 to 32, ``r`` from 2^-20 to 1/2, ``a = 0``, and ``b`` from 1 to 2^40.
        - On the decay: ``n`` from 1 to 32, ``r`` from 1 to 8, ``a`` from 2^-20 to 1/2, and ``b`` from 2^4 to 2^40.
        - On the tail: ``n`` from 1 to 32, ``r`` from 8 to 2^9, ``a`` from 2^-20 to 4, and ``b`` from 2^9 to 2^40.

        ``n`` stops at `_HIGHEST_ORDER`. A higher order would hardly change the difficulty.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("r", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", -40.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary=(
                    "The root of $E_1$ lies close to the singularity at 0, and the interval can reach extremely far "
                    "into the flat tail. The wider the interval, the harder the test problems tend to be."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 5.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("r", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("a", 0.0, 0.0, 1.0),
                    ParamAxis("b", 0.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=90,
                summary=(
                    "The order is 2 or higher, the interval starts at 0, where the function is finite, and the root "
                    "lies close to 0. Most of these test problems are easy, and even higher orders would hardly change "
                    "that."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 5.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("r", 0.0, 3.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 4.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary=(
                    "The root lies on the decay, and the interval can reach extremely far into the flat tail. The "
                    "wider the interval, the harder the test problems. Even higher orders would hardly change the "
                    "difficulty."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 5.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("r", 3.0, 9.0, 0.25, ParamNotation.POW2),
                    ParamAxis("a", -20.0, 2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 9.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The root lies far out on the tail, where the function is extremely small. The further out the "
                    "root lies and the wider the interval, the harder the test problems tend to be. Even higher orders "
                    "would hardly change the difficulty."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, r: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ExponentialIntegralEnParamConditions
        if not (1.0 <= n <= _HIGHEST_ORDER and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not 0.0 <= a < r < b:
            return ParamTupleValidity.new_invalid(conditions.A_IS_NOT_NEGATIVE_AND_ROOT_IS_INSIDE_INTERVAL)
        elif n == 1.0 and a == 0.0:
            return ParamTupleValidity.new_invalid(conditions.AT_N_1_A_IS_POSITIVE)
        elif not exponential_integral_e_n(int(n), r) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        else:
            return ParamTupleValidity.new_valid()

    # E_1(1) = 0.21938393439552029 and E_1(2) = 0.04890051070806112; n*E_(n+1)(x) = exp(-x) - x*E_n(x) gives the values
    # of the higher orders.
    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "r": 1.0, "a": 0.25, "b": 8.0}, x=1.0, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"n": 1.0, "r": 1.0, "a": 0.25, "b": 8.0}, x=2.0, c=0.0, expected=-0.17048342368745917, rtol=1e-14
        ),
        # E_2(0) - E_2(1), with E_2(0) = 1 and E_2(1) = exp(-1) - E_1(1)
        FormulaTestCase.value(
            params={"n": 2.0, "r": 1.0, "a": 0.0, "b": 8.0},
            x=0.0,
            c=0.0,
            expected=1.0 - math.exp(-1.0) + 0.21938393439552029,
            rtol=1e-14,
        ),
        # E_3(0) - E_3(1), with E_3(0) = 1/2 and E_3(1) = E_1(1)/2
        FormulaTestCase.value(
            params={"n": 3.0, "r": 1.0, "a": 0.0, "b": 8.0},
            x=0.0,
            c=0.0,
            expected=0.5 - 0.5 * 0.21938393439552029,
            rtol=1e-14,
        ),
        # c = 1 stretches x about 0 by the factor 1/2, so x = 4 is u = 2
        FormulaTestCase.value(params={"n": 1.0, "r": 1.0, "a": 0.25, "b": 8.0}, x=2.0, c=1.0, expected=0.0),
        FormulaTestCase.value(
            params={"n": 1.0, "r": 1.0, "a": 0.25, "b": 8.0}, x=4.0, c=1.0, expected=-0.17048342368745917, rtol=1e-14
        ),
        # c = -0.5 shifts x, so x = 1.5 is u = 2
        FormulaTestCase.value(params={"n": 1.0, "r": 1.0, "a": 0.25, "b": 8.0}, x=0.5, c=-0.5, expected=0.0),
        FormulaTestCase.value(
            params={"n": 1.0, "r": 1.0, "a": 0.25, "b": 8.0}, x=1.5, c=-0.5, expected=-0.17048342368745917, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"n": 0.0, "r": 1.0, "a": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "r": 1.0, "a": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 33.0, "r": 1.0, "a": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "r": 1.0, "a": 0.0, "b": 8.0}),  # E_1 is infinite at the lower bound
        FormulaTestCase.invalid(params={"n": 2.0, "r": 1.0, "a": -0.25, "b": 8.0}),  # the lower bound below the domain
        FormulaTestCase.invalid(params={"n": 2.0, "r": 0.25, "a": 0.25, "b": 8.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"n": 2.0, "r": 8.0, "a": 0.25, "b": 8.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "r": 700.0, "a": 0.25, "b": 1024.0}),  # E_n is too small at the root
        FormulaTestCase.interval_bounds(params={"n": 1.0, "r": 1.0, "a": 0.25, "b": 8.0}, expected=(0.25, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ExponentialIntegralEnPresentation(FormulaPresentation, formula=ExponentialIntegralEn):
    """This class declares what a reader sees of `ExponentialIntegralEn`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=r"The order of $E_{\param{n}}$. It decides how the function behaves next to 0, and hardly matters "
            r"far from 0.",
        ),
        ParamPresentation("r", latex_symbol="r", meaning=r"The location of the root at $\c = 0$."),
        ParamPresentation(
            "a",
            latex_symbol="a",
            meaning=r"The lower bound of the interval. It can be 0 from $\param{n} = 2$ on, where the function is "
            r"finite at 0.",
        ),
        ParamPresentation("b", latex_symbol="b"),
    )
    definitions = ((r"\tmp{u}", HALF_LINE_POSITION_LATEX),)
    expression = r"E_{\param{n}}(\tmp{u}) - E_{\param{n}}(\param{r})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "The exponential integral of an integer order, minus a level, with 1 root. The function decreases from the "
        "lower end of its domain, where it is infinite for order 1 and finite for every higher order. It then goes to "
        "0 like an exponential, so its tail is nearly flat."
    )
    notes = (
        r"$E_{\param{n}}$ is the exponential integral of order $\param{n}$, $$E_{\param{n}}(\x) = \int_1^{\infty} "
        r"\frac{e^{-\x t}}{t^{\param{n}}} \, dt.$$ For a large $\x$, it is about $\frac{e^{-\x}}{\x + \param{n}}$.",
        r"Next to 0, the order decides how the function behaves. $E_1$ goes to infinity there, about as $-\gamma - "
        r"\ln(\x)$, with $\gamma$ Euler's constant. From order 2 on, $E_{\param{n}}(0) = \frac{1}{\param{n} - 1}$. The "
        r"slope at 0 is infinite for order 2, and finite for every higher order.",
        shifts_or_stretches_x_note(),
        root_moves_by_c_note(r"\param{r}"),
        shifted_or_stretched_position_and_offsets_note(),
        r"Next to the root, $f$ is computed with full precision. Where $\tmp{u}$ and $\param{r}$ are at most 1, it is "
        r"the sum of the term-by-term differences of the power series of $E_{\param{n}}$ at $\tmp{u}$ and "
        r"$\param{r}$. Otherwise, it is the Taylor series of $E_{\param{n}}$ in powers of $\Delta$, without its "
        r"constant term.",
    )
    effect_of_c = ShiftsOrStretchesX()
