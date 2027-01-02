"""This formula is Hadamard's gamma function minus its value at the root, ``H(u) - H(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    POSITION_SHIFTED_OR_STRETCHED_ABOUT_UPPER_BOUND_LATEX,
    SHIFT_OR_STRETCH_ABOUT_UPPER_BOUND_EFFECT_OF_C,
    position_and_offset_shifted_or_stretched_about_upper_bound,
    stretch_about_upper_bound_note,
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
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation
from sunnbear._core.utils.double_double import DoubleDouble, dd_sub, two_sum
from sunnbear._core.utils.math_functions import (
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    dd_hadamards_gamma_function,
)


class HadamardsGammaFunctionParamConditions(ParamConditionsEnum):
    """`HadamardsGammaFunctionParamConditions` holds the conditions on the parameters of `HadamardsGammaFunction`."""

    ROOT_IS_INSIDE_INTERVAL = r"$\param{a} < \param{r} < \param{b}$, so that the root lies inside the interval"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at $\param{a}$ and $\param{b}$, for $\c = 0$"
    FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"$\fn{H}(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )


class HadamardsGammaFunction(Formula):
    """`HadamardsGammaFunction` is ``H(u) - H(r)`` on ``[a, b]``, with ``H`` Hadamard's gamma function.

    ``H(u)`` is ``(k - 1)!`` at each integer ``u = k`` above 0, as ``Gamma(u)`` is, but ``H`` has no poles. It is
    positive everywhere:

    - left of 0, it falls to 0 faster than any exponential;
    - between 1.27 and 1.84, it falls slightly, from 1.015 to 0.9915; this range is the shallow dip;
    - right of the dip, it grows as fast as the gamma function.

    The parameters are:

    - ``r`` is the root at ``c = 0``. If ``r`` lies in the dip, 1 further root lies on each side of ``r``.
    - ``a`` and ``b`` are the bounds of the interval.

    A tuple is valid only when the function has opposite signs at both bounds.

    ``c`` moves the root to ``x = r + c``. ``u`` is ``x - c`` for ``c >= 0``. For ``c < 0``, ``u`` is x stretched about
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
    param_conditions = (HadamardsGammaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, a: float, b: float) -> float:
        """Evaluate ``H(r + offset) - H(r)``, with ``offset`` the offset of ``u`` from the root."""
        _, offset = position_and_offset_shifted_or_stretched_about_upper_bound(x, c, r, b)
        return dd_sub(
            dd_hadamards_gamma_function(two_sum(r, offset)), dd_hadamards_gamma_function(DoubleDouble(r, 0.0))
        ).hi

    def interval_bounds(self, r: float, a: float, b: float) -> tuple[float, float]:
        """Return the interval ``[a, b]``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a root where ``H`` grows fast, a level across the shallow dip, and a root on the flat tail.

        - Where ``H`` grows fast: ``r`` from 2.5 to 60, with ``a = 1`` and ``b`` from 3 to 96.
        - Across the shallow dip: ``r`` from 1.3 to 1.8, with ``a`` from -10 to 0.8 and ``b`` from 2.1 to 10.
        - On the flat tail: ``r`` from -160 to 0, with ``a`` from -2^30 to -1 and ``b`` from 1 to 40.
        """
        return (
            ParamProductGrid(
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
            ParamProductGrid(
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
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -160.0, 0.0, 1.0),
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

    def check_param_tuple_validity(self, r: float, a: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = HadamardsGammaFunctionParamConditions
        if not a < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)

        # on the tail, |f| approaches the level H(r), so the lower limit on the level keeps |f| from underflowing to 0
        level = dd_hadamards_gamma_function(DoubleDouble(r, 0.0)).hi
        if not level >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        elif not self._has_opposite_signs_at_bounds(r, a, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"r": 3.0, "a": 1.0, "b": 5.0}, x=3.0, c=0.0, expected=0.0),
        # H(4) - H(3) = 3! - 2!
        FormulaTestCase.value(params={"r": 3.0, "a": 1.0, "b": 5.0}, x=4.0, c=0.0, expected=4.0, rtol=1e-15),
        FormulaTestCase.value(params={"r": 3.0, "a": 1.0, "b": 5.0}, x=4.5, c=0.5, expected=4.0, rtol=1e-15),
        # c = -1 stretches x about b = 5 by the factor 2/3, so x = 3.5 is u = 4
        FormulaTestCase.value(params={"r": 3.0, "a": 1.0, "b": 5.0}, x=3.5, c=-1.0, expected=4.0, rtol=1e-14),
        # H(0) - H(3) = log(2) - 2!
        FormulaTestCase.value(
            params={"r": 3.0, "a": 0.0, "b": 5.0}, x=0.0, c=0.0, expected=math.log(2.0) - 2.0, rtol=1e-15
        ),
        FormulaTestCase.invalid(params={"r": 5.0, "a": 1.0, "b": 5.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"r": 1.0, "a": 1.0, "b": 5.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"r": -170.0, "a": -200.0, "b": 1.0}),  # the level H(r) is too low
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
        (r"\tmp{u}", POSITION_SHIFTED_OR_STRETCHED_ABOUT_UPPER_BOUND_LATEX),
    )
    expression = r"\fn{H}(\tmp{u}) - \fn{H}(\param{r})"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "Hadamard's gamma function minus a level, with 1 or 3 roots. It equals the factorials at the integers above 0, "
        "as the gamma function does, but has no poles. From left to right, it rises from an extremely flat tail, falls "
        "slightly in a shallow dip, and then grows faster than any exponential."
    )
    notes = (
        r"$\fn{H}(k) = (k - 1)!$ at every integer $k > 0$, as for $\Gamma$. $\psi$ is the digamma function "
        r"$\frac{\Gamma'}{\Gamma}$. Its poles and those of $\Gamma$ cancel in $\fn{H}$, whose value at an integer $k "
        r"\le 0$ is the limit there.",
        root_moves_by_c_note(r"\param{r}"),
        stretch_about_upper_bound_note(r"\fn{H}"),
        r"The 2 values of $\fn{H}$ are computed and subtracted with about 70 correct bits, so that $f$ keeps full "
        r"precision next to the root.",
    )
    effect_of_c = SHIFT_OR_STRETCH_ABOUT_UPPER_BOUND_EFFECT_OF_C
