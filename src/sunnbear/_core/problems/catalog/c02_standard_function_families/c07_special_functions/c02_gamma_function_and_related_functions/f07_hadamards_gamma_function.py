"""This formula is Hadamard's gamma function minus its value at the root, ``H(y) - H(r)``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.double_double import DoubleDouble, dd_sub, two_sum
from sunnbear._core.utils.math_functions import (
    HIGHEST_N_DECADES_OF_FUNCTION_VALUES,
    dd_hadamards_gamma_function,
    offset_from_root,
)

# Some solvers square the function's values. `_HIGHEST_ABS_FUNCTION_VALUE` is therefore the square root of
# ``10^HIGHEST_N_DECADES_OF_FUNCTION_VALUES``. `_LOWEST_LEVEL`, its inverse, is the lowest allowed value of ``H(r)``,
# the level that the formula subtracts.
_HIGHEST_ABS_FUNCTION_VALUE = 10.0 ** (0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)
_LOWEST_LEVEL = 10.0 ** (-0.5 * HIGHEST_N_DECADES_OF_FUNCTION_VALUES)


class HadamardsGammaFunction(Formula):
    """`HadamardsGammaFunction` is ``H(y) - H(r)`` on ``[a, b]``, with ``H`` Hadamard's gamma function.

    ``H(y)`` is ``(k - 1)!`` at each integer ``y = k`` above 0, as ``Gamma(y)`` is, but ``H`` has no poles. It is
    positive everywhere:

    - left of 0, it falls to 0 faster than any exponential;
    - between 1.27 and 1.84, it falls slightly, from 1.015 to 0.9915; this range is the shallow dip;
    - right of the dip, it grows as fast as the gamma function.

    The parameters are:

    - ``r`` is the root at ``c = 0``. If ``r`` lies in the dip, 1 further root lies on each side of ``r``.
    - ``a`` and ``b`` are the bounds of the interval.

    A tuple is valid only when the function has opposite signs at both bounds.

    ``c`` moves the root to ``x = r + c``. ``y`` is ``x - c`` for ``c >= 0``. For ``c < 0``, ``y`` is x stretched about
    ``b``, because a shift could evaluate ``H`` so far right of ``b`` that ``H`` overflows.

    The 2 values of ``H`` are subtracted as double-doubles, because they nearly cancel next to the root.

    References:
        - Davis, P. J. (1959). Leonhard Euler's integral: A historical profile of the gamma function. The American
          Mathematical Monthly, 66(10), 849-869. https://doi.org/10.2307/2309786
        - Alzer, H. (2009). A superadditive property of Hadamard's gamma function. Abhandlungen aus dem Mathematischen
          Seminar der Universität Hamburg, 79(1), 11-23. https://doi.org/10.1007/s12188-008-0009-5
    """

    number = (2, 7, 2, 7)
    name = "Hadamard's gamma function"
    stable_id = "o4ghm3rs"
    param_names = ("r", "a", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, a: float, b: float) -> float:
        """Evaluate ``H(r + u) - H(r)``, with ``u`` the offset of ``y`` from the root."""
        u = offset_from_root(x, c, r)
        if c < 0.0:
            # stretching x about b multiplies its offset from the moved root, x - c - r, by this factor
            u *= (b - r) / (b - r - c)
        return dd_sub(dd_hadamards_gamma_function(two_sum(r, u)), dd_hadamards_gamma_function(DoubleDouble(r, 0.0))).hi

    def interval_bounds(self, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a root where ``H`` grows fast, a level across the shallow dip, and a root on the flat tail.

        - Where ``H`` grows fast: ``r`` from 2.5 to 60, with ``a = 1`` and ``b`` from 3 to 96.
        - Across the shallow dip: ``r`` from 1.3 to 1.8, with ``a`` from -10 to 0.8 and ``b`` from 2.1 to 10.
        - On the flat tail: ``r`` from -80 to 0, with ``a`` from -2^30 to -1 and ``b`` from 1 to 40.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", 2.5, 60.0, 0.5),
                    ParamAxis("a", 1.0, 1.0, 1.0),
                    ParamAxis("b", 3.0, 96.0, 1.0),
                ),
                n_tuples=120,
                summary=(
                    "The root lies where the function grows faster than any exponential. The further right the "
                    "interval reaches, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", 1.3, 1.8, 0.01),
                    ParamAxis("a", -10.0, 0.8, 0.1),
                    ParamAxis("b", 2.1, 10.0, 0.1),
                ),
                n_tuples=120,
                summary=(
                    "The level crosses the function 3 times around its shallow dip, so 3 roots lie close together "
                    "where the function is nearly flat."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", -80.0, 0.0, 1.0),
                    ParamAxis("a", 0.0, 30.0, 0.25, ParamNotation.NEG_POW2),
                    ParamAxis("b", 1.0, 40.0, 1.0),
                ),
                n_tuples=170,
                summary=(
                    "The root lies at 0 or on the tail left of it, where the function gets extremely small and nearly "
                    "flat. The further left the interval reaches, the harder the test problems."
                ),
            ),
        )

    def is_param_tuple_valid(self, r: float, a: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not a < r < b:
            return False
        else:
            # Checking 2 values shows whether f stays within the limits for every ``c``, because ``y`` is at most `b`:
            #
            # - ``H(b)``, for the upper limit: ``H`` is positive, and left of `b` it is at most the larger of ``H(b)``
            #   and 1.015;
            # - the level ``H(r)``, for the lower limit: on the tail, ``|f|`` approaches ``H(r)``.
            level = dd_hadamards_gamma_function(DoubleDouble(r, 0.0)).hi
            hadamards_gamma_at_upper_bound = dd_hadamards_gamma_function(DoubleDouble(b, 0.0)).hi
            if level >= _LOWEST_LEVEL and hadamards_gamma_at_upper_bound <= _HIGHEST_ABS_FUNCTION_VALUE:
                return self._has_opposite_signs_at_bounds(r, a, b)
            else:
                return False

    test_cases = (
        FormulaTestCase.value(params={"r": 3.0, "a": 1.0, "b": 5.0}, x=3.0, c=0.0, expected=0.0),
        # H(4) - H(3) = 3! - 2!
        FormulaTestCase.value(params={"r": 3.0, "a": 1.0, "b": 5.0}, x=4.0, c=0.0, expected=4.0, rtol=1e-15),
        FormulaTestCase.value(params={"r": 3.0, "a": 1.0, "b": 5.0}, x=4.5, c=0.5, expected=4.0, rtol=1e-15),
        # c = -1 stretches x about b = 5 by the factor 2/3, so x = 3.5 is y = 4
        FormulaTestCase.value(params={"r": 3.0, "a": 1.0, "b": 5.0}, x=3.5, c=-1.0, expected=4.0, rtol=1e-14),
        # H(0) - H(3) = log(2) - 2!
        FormulaTestCase.value(
            params={"r": 3.0, "a": 0.0, "b": 5.0}, x=0.0, c=0.0, expected=math.log(2.0) - 2.0, rtol=1e-15
        ),
        FormulaTestCase.invalid(params={"r": 5.0, "a": 1.0, "b": 5.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"r": 1.0, "a": 1.0, "b": 5.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"r": -96.0, "a": -200.0, "b": 1.0}),  # the level H(r) is too low
        FormulaTestCase.invalid(params={"r": 3.0, "a": 1.0, "b": 97.5}),  # f gets too large at the upper bound
        FormulaTestCase.invalid(params={"r": 3.0, "a": 1.0, "b": 200.0}),  # H overflows at the upper bound
        FormulaTestCase.invalid(params={"r": 1.5, "a": 0.0, "b": 1.7}),  # 2 roots, and f is negative at both bounds
        FormulaTestCase.interval_bounds(params={"r": 3.0, "a": 1.0, "b": 5.0}, expected=(1.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class HadamardsGammaFunctionPresentation(FormulaPresentation, formula=HadamardsGammaFunction):
    """This class declares what a reader sees of `HadamardsGammaFunction`."""

    param_presentations = (
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of the root at $\c = 0$. If $\param{r}$ lies where $\fn{H}$ falls slightly, between "
                r"1.27 and 1.84, 1 further root lies on each side of $\param{r}$."
            ),
        ),
        ParamPresentation("a", latex_symbol="a", meaning="The lower bound of the interval."),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = (
        (
            r"\fn{H}(\x)",
            r"\Gamma(\x) \left(1 + \frac{\sin(\pi \x)}{2 \pi} \left(\psi\left(\frac{\x}{2}\right) - "
            r"\psi\left(\frac{\x + 1}{2}\right)\right)\right)",
        ),
        (r"\fn{H_r}(\x)", r"\fn{H}(\x) - \fn{H}(\param{r})"),
        (
            r"\tmp{y}",
            r"\begin{cases} \x - \c & \text{for}\: \c \ge 0 \\ \param{b} - \frac{\param{b} - \param{r}}{\param{b} - "
            r"\param{r} - \c} (\param{b} - \x) & \text{for}\: \c < 0 \end{cases}",
        ),
    )
    expression = r"\fn{H_r}(\tmp{y})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "Hadamard's gamma function minus a level, with 1 or 3 roots. It equals the factorials at the integers above 0, "
        "as the gamma function does, but has no poles. From left to right, it rises from an extremely flat tail, falls "
        "slightly in a shallow dip, and then grows faster than any exponential."
    )
    notes = (
        r"$\fn{H}(k) = (k - 1)!$ at every integer $k > 0$, as for $\Gamma$. $\psi$ is the digamma function "
        r"$\frac{\Gamma'}{\Gamma}$. Its poles and those of $\Gamma$ cancel in $\fn{H}$, whose value at an integer "
        r"$k \le 0$ is the limit there.",
        root_moves_by_c_note(r"\param{r}"),
        r"For a negative $\c$, $\x$ is stretched about the upper bound, because a shift could evaluate $\fn{H}$ so far "
        r"right of that bound that $\fn{H}$ overflows.",
        r"The 2 values of $\fn{H}$ are computed and subtracted with about 70 correct bits, so that $f$ keeps full "
        "precision next to the root.",
    )
    param_conditions = (
        r"$\param{a} < \param{r} < \param{b}$, so that the root lies inside the interval",
        r"$f$ has opposite signs at $\param{a}$ and $\param{b}$, for $\c = 0$",
        r"$|f| \le 10^{150}$ for every $\c$ of the benchmark, and $\fn{H}(\param{r}) \ge 10^{-150}$, because some "
        "solvers square the function's values",
    )
    effect_of_c = OtherEffectOfC(
        sentence=(
            "Shifts the function along the x-axis, or stretches it about the upper bound of the interval when the "
            "shift would move the function left."
        )
    )
