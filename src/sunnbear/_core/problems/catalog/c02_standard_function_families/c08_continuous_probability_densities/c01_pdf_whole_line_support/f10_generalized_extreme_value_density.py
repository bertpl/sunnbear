"""This formula is the generalized extreme value density minus its value at the root, ``p(x - c) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    HIGHEST_LOG10_DISTANCE_ALONG_TAIL,
    INTERVAL_AROUND_ROOT_LATEX,
    LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    DensityParamConditions,
    check_distribution_param_tuple_validity,
    density_difference,
    interval_around_root,
    log_density_ratio_note,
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
from sunnbear._core.utils.math_functions import (
    generalized_extreme_value_log_density,
    generalized_extreme_value_log_density_ratio,
    offset_from_root,
)


class GeneralizedExtremeValueDensityParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `GeneralizedExtremeValueDensity`."""

    XI_IS_ABOVE_MINUS_1 = r"$\param{xi} > -1$, because at $-1$ and below, the density no longer falls to 0 at its end"
    ROOT_IS_INSIDE_SUPPORT = r"$1 + \param{xi} \param{r} > 0$, so that the root lies inside the support"


class GeneralizedExtremeValueDensity(Formula):
    """`GeneralizedExtremeValueDensity` is ``p(x - c) - p(r)``, with ``p`` the generalized extreme value density.

    The density is ``p(u) = t^(xi + 1)*exp(-t)``, with ``t = (1 + xi*u)^(-1/xi)``, and ``t = exp(-u)`` at ``xi = 0``.
    The shape ``xi`` decides where the support lies:

    - above 0, it starts at ``-1/xi``, and the right tail falls only as a power of ``u``;
    - at 0, it is the whole line, and the right tail falls exponentially;
    - below 0, it ends at ``-1/xi``.

    Past an end of the support, ``p`` is 0. The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 1, 10)
    name = "Generalized extreme value density"
    stable_id = "d3hdrhec"
    param_names = ("xi", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (GeneralizedExtremeValueDensityParamConditions, DensityParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, xi: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``; past an end of the support, ``D`` is minus infinity."""
        offset = offset_from_root(x, c, r)
        return density_difference(
            generalized_extreme_value_log_density(r, xi),
            generalized_extreme_value_log_density(x - c, xi),
            generalized_extreme_value_log_density_ratio(offset, r, xi),
        )

    def interval_bounds(self, xi: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 3 with the interval on 1 side of the origin, and 2 with the origin inside the interval.

        Of the 3 recipes with the interval on 1 side, 2 have the root right of the origin. These split on the sign of
        ``xi``, because only a positive ``xi`` gives a tail that falls so slowly that the root can lie extremely far out
        in it.

        The recipes have their own ranges, because `whole_line_recipes` in the module `helpers` gives every sign of
        ``xi`` the same range of ``r``.
        """
        xi_axis = ParamAxis("xi", -1.0, 1.0, 0.05)
        r_axis_right_of_origin = ParamAxis("r", -1.0, 1.0, 0.05, ParamNotation.POW10)
        d1_axis_up_to_origin = ParamAxis("d1", -2.0, 0.0, 0.05, ParamNotation.POW10)
        d2_axis_up_to_far_right = ParamAxis("d2", -2.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10)
        d1_axis_up_to_far_left = ParamAxis("d1", -2.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", 0.1, 10.0, 0.1),
                    ParamAxis("r", 0.0, 4.0, 0.05, ParamNotation.POW10),
                    d1_axis_up_to_origin,
                    d2_axis_up_to_far_right,
                ),
                n_tuples=150,
                summary=(
                    r"The root lies on the right flank, up to far out in a tail that falls only as a power of $\x$. "
                    r"Wide intervals are harder. A root still further out hardly changes the difficulty. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", -1.0, 0.0, 0.05),
                    r_axis_right_of_origin,
                    d1_axis_up_to_origin,
                    d2_axis_up_to_far_right,
                ),
                n_tuples=120,
                summary=(
                    "The root lies right of the density's origin. The tail falls exponentially, or the density ends "
                    "at a finite point, which many of the intervals reach past. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    xi_axis,
                    ParamAxis("r", -1.0, 2.0, 0.05, ParamNotation.NEG_POW10),
                    d1_axis_up_to_far_left,
                    ParamAxis("d2", -2.0, 0.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=180,
                summary=(
                    "The root lies left of the density's origin, up to far out in the left tail, where the density is "
                    "extremely small. Test problems get harder further out. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    xi_axis,
                    r_axis_right_of_origin,
                    ParamAxis("d1", 0.05, 1.0, 0.05, ParamNotation.POW10),
                    d2_axis_up_to_far_right,
                ),
                n_tuples=50,
                summary=(
                    "The root lies right of the density's origin, and the interval reaches past it. About half of the "
                    "intervals hold the density's maximum. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    xi_axis,
                    ParamAxis("r", -10.0, -0.1, 0.1),
                    d1_axis_up_to_far_left,
                    ParamAxis("d2", 0.05, 1.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=70,
                summary=(
                    "The root lies left of the density's origin, and the interval reaches past it. Most of the "
                    "intervals hold the density's maximum. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
        )

    def check_param_tuple_validity(self, xi: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GeneralizedExtremeValueDensityParamConditions
        if not xi > -1.0:
            return ParamTupleValidity.new_invalid(conditions.XI_IS_ABOVE_MINUS_1)
        elif not 1.0 + xi * r > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_SUPPORT)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (xi, r, d1, d2),
                interval=self.interval_bounds(xi, r, d1, d2),
                log_density_at_root=generalized_extreme_value_log_density(r, xi),
            )

    test_cases = (
        FormulaTestCase.value(params={"xi": 0.5, "r": 1.0, "d1": 0.5, "d2": 1.0}, x=1.5, c=0.5, expected=0.0),  # root
        # p(3) - p(1), with x - c = 3; at xi = 1, t is 1/(1 + u) and p is t^2*e^-t
        FormulaTestCase.value(
            params={"xi": 1.0, "r": 1.0, "d1": 0.5, "d2": 4.0},
            x=4.0,
            c=1.0,
            expected=math.exp(-0.25) / 16.0 - math.exp(-0.5) / 4.0,
            rtol=1e-14,
        ),
        # p(0) - p(1) at xi = 0, where p is exp(-u - e^-u)
        FormulaTestCase.value(
            params={"xi": 0.0, "r": 1.0, "d1": 1.5, "d2": 2.0},
            x=0.0,
            c=0.0,
            expected=math.exp(-1.0) - math.exp(-1.0 - math.exp(-1.0)),
            rtol=1e-14,
        ),
        # -p(1), past the support's upper end 2; at xi = -1/2, t is (1 - u/2)^2 and p is sqrt(t)*e^-t
        FormulaTestCase.value(
            params={"xi": -0.5, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=3.0,
            c=0.0,
            expected=-0.5 * math.exp(-0.25),
            rtol=1e-14,
        ),
        # -p(-1), past the support's lower end -2; at xi = 1/2, t is (1 + u/2)^-2 and p is t^(3/2)*e^-t
        FormulaTestCase.value(
            params={"xi": 0.5, "r": -1.0, "d1": 3.0, "d2": 0.5},
            x=-3.0,
            c=0.0,
            expected=-8.0 * math.exp(-4.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"xi": -1.0, "r": -1.0, "d1": 0.5, "d2": 0.5}),  # xi <= -1
        FormulaTestCase.invalid(params={"xi": 0.5, "r": -3.0, "d1": 0.5, "d2": 0.5}),  # the root below the support
        FormulaTestCase.invalid(params={"xi": 0.5, "r": -1.0, "d1": -0.5, "d2": 0.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"xi": 0.0, "r": -1.0, "d1": 1.0, "d2": 6.0}),  # the 2nd root, near 1.5, inside
        FormulaTestCase.invalid(params={"xi": 0.0, "r": -7.0, "d1": 0.1, "d2": 0.1}),  # the level below 2^-1000
        # f is about 9*10^-304 at the lower bound and -9*10^-304 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"xi": 0.5, "r": 1e-302, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"xi": 0.5, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GeneralizedExtremeValueDensityPresentation(FormulaPresentation, formula=GeneralizedExtremeValueDensity):
    """This class declares what a reader sees of `GeneralizedExtremeValueDensity`."""

    param_presentations = (
        ParamPresentation(
            "xi",
            latex_symbol=r"\xi",
            meaning=(
                r"The shape. Above 0, the density starts at $\x = -1 / \param{xi}$, and its right tail falls only as a "
                r"power of $\x$. Below 0, the density ends at $\x = -1 / \param{xi}$. At 0, it has no end, and its "
                r"right tail falls exponentially."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (
            r"\fn{t}(\x)",
            r"\begin{cases} (1 + \param{xi} \x)^{-1 / \param{xi}} & \text{if } \param{xi} \ne 0 \\ "
            r"e^{-\x} & \text{otherwise} \end{cases}",
        ),
        (
            r"\fn{p}(\x)",
            r"\begin{cases} \fn{t}(\x)^{\param{xi} + 1} e^{-\fn{t}(\x)} & \text{if } 1 + \param{xi} \x > 0 \\ "
            r"0 & \text{otherwise} \end{cases}",
        ),
    )
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The generalized extreme value density, a skewed bell shifted down by its value at the root. Depending on its "
        "shape, it starts at a finite point, ends at a finite point or has no end."
    )
    notes = (
        r"$\fn{p}$ is the density of the generalized extreme value distribution, which describes the largest of many "
        r"values, such as the highest flood of a year. $\fn{p}$ needs no normalizing constant.",
        r"For $\param{xi} \ne 0$, the support has 1 end, at $\x = -1 / \param{xi}$: its lower end for a positive "
        r"$\param{xi}$, and its upper end for a negative one. The density falls to 0 there, and is 0 past that end, "
        r"which may lie inside the interval.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"v \left(e^{-w} - 1 - \param{xi}\right) - e^{-w} \left(e^{-v} - 1 + v\right)",
            symbol_definitions=(
                (r"w", r"\ln(1 + \param{xi} \param{r}) / \param{xi}"),
                (r"v", r"\ln\left(1 + \frac{\param{xi} \Delta}{1 + \param{xi} \param{r}}\right) / \param{xi}"),
            ),
        ),
        r"At $\param{xi} = 0$, $w$ and $v$ take their limits $\param{r}$ and $\Delta$.",
        OFFSET_FROM_ROOT_NOTE,
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
