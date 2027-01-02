"""This formula is the Styblinski-Tang function in 1 dimension minus a level: 2 valleys with a hump between them."""

from sunnbear._core.problems.catalog.presentation_notes import (
    c_range_too_narrow_reason,
    every_root_moves_by_c_note,
    offset_from_root_note,
)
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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import offset_from_root

# These are the x-values of the lowest minimum and of the local maximum of the Styblinski-Tang function, each rounded to
# the nearest float. Both are roots of 4*x^3 - 32*x + 5.
_X_OF_LOWEST_MINIMUM = -2.903534027771177
_X_OF_LOCAL_MAXIMUM = 0.1567312567803401

# `_LOWEST_D_ABOVE_LOWEST_MINIMUM` is the smallest distance of the level above the lowest minimum. For a lower level,
# candidate validation finds no range of ``c`` that is wide enough.
_LOWEST_D_ABOVE_LOWEST_MINIMUM = 2.0**-30


class StyblinskiTangFunctionParamConditions(ParamConditionsEnum):
    """`StyblinskiTangFunctionParamConditions` holds the conditions on the parameters of `StyblinskiTangFunction`."""

    N_IS_1_OR_2 = r"$\param{n}$ is 1 or 2"
    AT_N_1_LEVEL_IS_AWAY_FROM_LOWEST_MINIMUM = (
        r"for $\param{n} = 1$, $\param{d} \ge 2^{-30}$, so that the level lies away from the lowest minimum, "
        rf"{c_range_too_narrow_reason()}"
    )
    UPPER_BOUND_LIES_RIGHT_OF_LOWEST_MINIMUM = r"$\param{b} > \tmp{m}_1$"
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f(\tmp{m}_1, 0)$ and $f(\param{b}, 0)$ have opposite signs"


class StyblinskiTangFunction(Formula):
    """`StyblinskiTangFunction` is ``F(x - c) - (F(m) + d)`` on ``[m1, b]``, with the Styblinski-Tang function ``F``.

    ``F(u) = (u^4 - 16*u^2 + 5*u)/2`` has 2 valleys of different depths, with a hump between them:

    - its lowest minimum, -39.17, lies at ``m1 = -2.9035``;
    - its local maximum, 0.20, lies at ``m2 = 0.1567``;
    - its higher minimum, -25.03, lies at 2.7468.

    The parameters set the level and the interval:

    - ``n`` picks the point ``m`` from which the level is measured: ``m1`` at ``n = 1``, and ``m2`` at
      ``n = 2``.
    - ``d`` is the distance of the level above ``F(m)``, at least 2^-30 at ``n = 1``. Below 0, which only ``n = 2``
      allows, the level lies below ``F(m)``.
    - ``b`` is the upper bound of the interval.

    A tuple is valid only when f has opposite signs at the 2 bounds, at ``c = 0``. The interval starts at the lowest
    minimum, so f is negative at the lower bound, and the interval holds 1 root or 3 roots.

    ``c`` shifts x, so the lowest minimum lies at ``x = m1 + c``.

    References:
        - Styblinski, M. A., & Tang, T.-S. (1990). Experiments in nonconvex optimization: Stochastic approximation with
          function smoothing and simulated annealing. Neural Networks 3(4), 467-483.
          https://doi.org/10.1016/0893-6080(90)90029-K
    """

    number = (2, 15, 10)
    name = "Styblinski-Tang function"
    stable_id = "nq7iwg80"
    param_names = ("n", "d", "b")
    param_conditions = (StyblinskiTangFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float, b: float) -> float:
        """Evaluate ``offset^2*(3*m^2 - 8 + 2*m*offset + offset^2/2) - d``, with ``offset = x - c - m``.

        The terms of ``F(m + offset) - F(m)`` are all at least quadratic in ``offset``, because ``m`` is a stationary
        point of ``F``. Subtracting the level from ``F(x - c)`` would cancel most digits next to a root close to ``m``.
        """
        if n == 1.0:
            m = _X_OF_LOWEST_MINIMUM
        else:
            m = _X_OF_LOCAL_MAXIMUM
        offset = offset_from_root(x, c, m)
        return offset * offset * (3.0 * m * m - 8.0 + offset * (2.0 * m + 0.5 * offset)) - d

    def interval_bounds(self, n: float, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[m1, b]``, which starts at the lowest minimum."""
        return (_X_OF_LOWEST_MINIMUM, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 1 next to the lowest minimum, 2 next to the local maximum, and 2 with levels at any height.

        - Next to the lowest minimum: ``d`` from 2^-30 to 1/4 above it, with 1 root, and ``b`` from 2^2 to 2^25.
        - Just above the local maximum: ``d`` from 2^-20 to 1, with 1 root, and ``b`` from 2^2 to 2^30.
        - Just below the local maximum: ``d`` from -1 to -2^-20, with 3 roots, and ``b`` from 2^2 to 2^30.
        - Narrow intervals: ``d`` from 0 to 100 above the lowest minimum, and ``b`` from 3 to 10.
        - Wide intervals: ``d`` from 1 to 2^20 above the lowest minimum, and ``b`` from 2^4 to 2^30.

        On intervals even wider than those of the recipes, most test problems get easier, because the solver's
        tolerance, a fixed fraction of the interval's width, is no longer small compared with the width of the valleys.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("d", -30.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 2.0, 25.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The root lies close to the lowest minimum, where the function is nearly flat, and the interval "
                    "reaches from the next valley to extremely far up the steep side. Wider intervals are harder up to "
                    "some width, beyond which they get easier."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 2.0, 2.0, 1.0),
                    ParamAxis("d", -20.0, 0.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 2.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The level lies above the local maximum, up to extremely close to it, so the function nearly has "
                    "a 2nd and a 3rd root there. The wider the interval, the harder the test problems. "
                    "On intervals wider than those of this recipe, the test problems get easier."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 2.0, 2.0, 1.0),
                    ParamAxis("d", -20.0, 0.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("b", 2.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The level lies below the local maximum, up to extremely close to it, so 2 of the 3 roots lie "
                    "close together there. Wider intervals are harder. On intervals wider than those of this "
                    "recipe, the test problems get easier."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("d", 0.0, 100.0, 2.0),
                    ParamAxis("b", 3.0, 10.0, 0.25),
                ),
                n_tuples=80,
                summary=(
                    "The interval ends a little beyond the 2 valleys, and the level varies from the lowest valley to "
                    "above the local maximum. These test problems are easy."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    ParamAxis("d", 0.0, 20.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", 4.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=90,
                summary=(
                    "The 2 valleys fill only a small part of the interval, and the level varies from low in the lowest "
                    "valley to far above the local maximum. Wider intervals are harder. On intervals wider than "
                    "those of this recipe, most test problems get easier."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = StyblinskiTangFunctionParamConditions
        if n not in (1.0, 2.0):
            return ParamTupleValidity.new_invalid(conditions.N_IS_1_OR_2)
        elif n == 1.0 and not d >= _LOWEST_D_ABOVE_LOWEST_MINIMUM:
            return ParamTupleValidity.new_invalid(conditions.AT_N_1_LEVEL_IS_AWAY_FROM_LOWEST_MINIMUM)
        elif not b > _X_OF_LOWEST_MINIMUM:
            return ParamTupleValidity.new_invalid(conditions.UPPER_BOUND_LIES_RIGHT_OF_LOWEST_MINIMUM)
        elif not self._has_opposite_signs_at_bounds(n, d, b):
            return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "d": 0.25, "b": 4.0}, x=_X_OF_LOWEST_MINIMUM, c=0.0, expected=-0.25),
        FormulaTestCase.value(params={"n": 2.0, "d": 0.5, "b": 4.0}, x=_X_OF_LOCAL_MAXIMUM, c=0.0, expected=-0.5),
        # F(4) is 10, F(1) is -5 and F(0) is 0; F(m1) is -39.16616570377142, and F(m2) is 0.19561235905535807
        FormulaTestCase.value(params={"n": 1.0, "d": 0.25, "b": 4.0}, x=4.0, c=0.0, expected=48.91616570377142),
        FormulaTestCase.value(params={"n": 1.0, "d": 0.25, "b": 4.0}, x=1.0, c=0.0, expected=33.91616570377142),
        FormulaTestCase.value(params={"n": 2.0, "d": 0.5, "b": 4.0}, x=4.0, c=0.0, expected=9.304387640944642),
        FormulaTestCase.value(params={"n": 2.0, "d": -0.5, "b": 4.0}, x=0.0, c=0.0, expected=0.30438764094464193),
        # c moves the curve, so f is F(0) - F(m1) - d
        FormulaTestCase.value(params={"n": 1.0, "d": 0.25, "b": 4.0}, x=0.5, c=0.5, expected=38.91616570377142),
        FormulaTestCase.invalid(params={"n": 3.0, "d": 0.5, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.25, "b": -4.0}),  # left of m1, although f(-4) is above 0
        FormulaTestCase.invalid(params={"n": 1.0, "d": -0.25, "b": 4.0}),  # the level lies below the lowest minimum
        FormulaTestCase.invalid(params={"n": 1.0, "d": 2.0**-31, "b": 4.0}),  # the level too close to the minimum
        FormulaTestCase.invalid(params={"n": 2.0, "d": 10.0, "b": 4.0}),  # F(4) - F(m2) is 9.8
        FormulaTestCase.interval_bounds(params={"n": 2.0, "d": 0.5, "b": 4.0}, expected=(_X_OF_LOWEST_MINIMUM, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class StyblinskiTangFunctionPresentation(FormulaPresentation, formula=StyblinskiTangFunction):
    """This class declares what a reader sees of `StyblinskiTangFunction`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                "Picks the point from which the level is measured: the lowest minimum for 1, and the local maximum "
                "between the 2 valleys for 2."
            ),
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The distance of the level above $\fn{F}(\tmp{m}_{\param{n}})$. Below 0, the level lies below that "
                "value."
            ),
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = (
        (
            r"\tmp{m}_k",
            r"\begin{cases} -2.9035\ldots & \text{for}\: k = 1 \\ 0.1567\ldots & \text{for}\: k = 2 \end{cases}",
        ),
        (r"\fn{F}(\x)", r"\frac{1}{2} \left(\x^4 - 16 \x^2 + 5 \x\right)"),
    )
    expression = r"\fn{F}(\x - \c) - \left(\fn{F}(\tmp{m}_{\param{n}}) + \param{d}\right)"
    interval = r"[\tmp{m}_1, \param{b}]"
    summary = (
        "The Styblinski-Tang function minus a level: a polynomial of degree 4 that has 2 valleys of different depths, "
        "with a hump between them. There is 1 root, or 3 roots if the level crosses both valleys."
    )
    notes = (
        r"$\fn{F}$ has its lowest minimum at $\tmp{m}_1$, and its local maximum, the top of the hump, at $\tmp{m}_2$. "
        r"Both are solutions of $4 \x^3 - 32 \x + 5 = 0$. The 3rd solution, 2.7468, is the location of the higher "
        r"minimum.",
        every_root_moves_by_c_note(),
        r"$f$ is computed as $$\Delta^2 \left(3 \tmp{m}_{\param{n}}^2 - 8 + 2 \tmp{m}_{\param{n}} \Delta + "
        r"\frac{\Delta^2}{2}\right) - \param{d},$$ with $\Delta$ the offset from $\tmp{m}_{\param{n}}$. No term "
        r"is linear in $\Delta$, because the slope of $\fn{F}$ is 0 at $\tmp{m}_{\param{n}}$.",
        r"The computed form keeps full precision at a level extremely close to $\fn{F}(\tmp{m}_{\param{n}})$. There, "
        r"subtracting the level from $\fn{F}(\x - \c)$ would cancel most digits.",
        offset_from_root_note(r"\tmp{m}_{\param{n}}", root_name=r"the point $\tmp{m}_{\param{n}}$"),
        r"The function was published to test minimizers. At $\c = 0$, the interval starts at the lowest minimum, so "
        r"$f$ is negative at the lower bound.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
