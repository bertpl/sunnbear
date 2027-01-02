"""This formula is the generalized extreme value CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    HIGHEST_LOG10_DISTANCE_ALONG_TAIL,
    INTERVAL_AROUND_ROOT_LATEX,
    LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    CDFParamConditions,
    check_distribution_param_tuple_validity,
    interval_around_root,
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
    generalized_extreme_value_cdf_difference,
    generalized_extreme_value_log_density,
    offset_from_root,
)


class GeneralizedExtremeValueCDFParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `GeneralizedExtremeValueCDF`."""

    XI_IS_ABOVE_MINUS_1 = (
        r"$\param{xi} > -1$, because at $-1$ and below, the slope of $\fn{F}$ no longer falls to 0 at the end of the "
        r"distribution"
    )
    ROOT_IS_INSIDE_SUPPORT = r"$1 + \param{xi} \param{r} > 0$, so that the root lies inside the support"


class GeneralizedExtremeValueCDF(Formula):
    """`GeneralizedExtremeValueCDF` is ``F(x - c) - F(r)``, with ``F`` the generalized extreme value CDF.

    The CDF is ``F(u) = exp(-t)``, with ``t = (1 + xi*u)^(-1/xi)``, and ``t = exp(-u)`` at ``xi = 0``. The shape ``xi``
    decides where the support lies:

    - above 0, it starts at ``-1/xi``, below which ``F`` is 0, and ``1 - F`` falls only as a power of ``u``;
    - at 0, it is the whole line, and ``1 - F`` falls exponentially;
    - below 0, it ends at ``-1/xi``, above which ``F`` is 1.

    Next to the root, ``F(x - c) - F(r)`` is computed as ``F(r)*expm1(z)``, with ``z`` the logarithm of
    ``F(x - c)/F(r)``. Where ``|z| > 1``, the 2 values of ``F`` are subtracted.

    The docstring of the category "Continuous cumulative distributions" describes the form and the other parameters.
    """

    number = (2, 9, 1, 10)
    name = "Generalized extreme value CDF"
    stable_id = "bk0zgt73"
    param_names = ("xi", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (GeneralizedExtremeValueCDFParamConditions, CDFParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, xi: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(x - c) - F(r)`` with `generalized_extreme_value_cdf_difference`."""
        return generalized_extreme_value_cdf_difference(offset_from_root(x, c, r), r, xi)

    def interval_bounds(self, xi: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: narrow intervals, wide intervals, 2 with a root above 0, and 1 with a root below 0.

        The 2 recipes with a root above 0 split on the sign of ``xi``, because only a positive ``xi`` gives a tail that
        falls so slowly that the root can lie extremely far out in it.

        The recipes have their own ranges, because `whole_line_recipes` in the module `helpers` gives every sign of
        ``xi`` the same range of ``r``.
        """
        r_axis_near_origin = ParamAxis("r", -2.0, 0.0, 0.05, ParamNotation.POW10)
        d1_axis_up_to_origin = ParamAxis("d1", -2.0, 0.0, 0.05, ParamNotation.POW10)
        d2_axis_up_to_far_right = ParamAxis("d2", -2.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", -1.0, 1.0, 0.05),
                    r_axis_near_origin,
                    d1_axis_up_to_origin,
                    ParamAxis("d2", -2.0, 0.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=70,
                summary=(
                    "The interval is narrow, and over it the function ranges from nearly straight to clearly curved. "
                    "These test problems are easy."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", -1.0, 10.0, 0.2),
                    r_axis_near_origin,
                    ParamAxis("d1", 0.2, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10),
                    ParamAxis("d2", 0.2, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10),
                ),
                n_tuples=110,
                summary=(
                    "The interval ranges from moderately wide to so wide that many of the functions look like a step. "
                    "Wider intervals are harder. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", 0.1, 10.0, 0.1),
                    ParamAxis("r", 0.0, 4.0, 0.05, ParamNotation.POW10),
                    d1_axis_up_to_origin,
                    d2_axis_up_to_far_right,
                ),
                n_tuples=150,
                summary=(
                    r"The root lies mostly right of the median, up to far out in a tail that nears 1 only as a power "
                    r"of $\x$. Wide intervals are harder. A root still further out hardly changes the difficulty. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", -1.0, 0.0, 0.05),
                    ParamAxis("r", 0.0, 1.0, 0.05, ParamNotation.POW10),
                    d1_axis_up_to_origin,
                    d2_axis_up_to_far_right,
                ),
                n_tuples=50,
                summary=(
                    "The root lies right of the median. The function nears 1 exponentially, or reaches it at a finite "
                    "point, which many of the intervals reach past. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("xi", -1.0, 1.0, 0.05),
                    ParamAxis("r", -2.0, 2.0, 0.05, ParamNotation.NEG_POW10),
                    ParamAxis("d1", -2.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10),
                    ParamAxis("d2", -2.0, 1.0, 0.05, ParamNotation.POW10),
                ),
                n_tuples=130,
                summary=(
                    "The root lies left of the median, up to far out in the left tail, where the function is extremely "
                    "close to 0. Wide intervals are harder. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
        )

    def check_param_tuple_validity(self, xi: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`.

        The generalized extreme value density needs no normalizing constant, so its log-density is the logarithm of the
        slope of ``F``.
        """
        conditions = GeneralizedExtremeValueCDFParamConditions
        if not xi > -1.0:
            return ParamTupleValidity.new_invalid(conditions.XI_IS_ABOVE_MINUS_1)
        elif not 1.0 + xi * r > 0.0:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_SUPPORT)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (xi, r, d1, d2),
                interval=self.interval_bounds(xi, r, d1, d2),
                is_cdf=True,
                log_density_at_root=generalized_extreme_value_log_density(r, xi),
            )

    test_cases = (
        FormulaTestCase.value(params={"xi": 0.5, "r": 1.0, "d1": 0.5, "d2": 1.0}, x=1.5, c=0.5, expected=0.0),  # root
        # F(3) - F(1), with x - c = 3; at xi = 1, t is 1/(1 + u)
        FormulaTestCase.value(
            params={"xi": 1.0, "r": 1.0, "d1": 0.5, "d2": 4.0},
            x=4.0,
            c=1.0,
            expected=math.exp(-0.25) - math.exp(-0.5),
            rtol=1e-14,
        ),
        # F(0) - F(-ln(2)) at xi = 0, where F is exp(-e^-u)
        FormulaTestCase.value(
            params={"xi": 0.0, "r": -math.log(2.0), "d1": 1.0, "d2": 1.5},
            x=0.0,
            c=0.0,
            expected=math.exp(-1.0) - math.exp(-2.0),
            rtol=1e-14,
        ),
        # 1 - F(1), past the support's upper end 2; at xi = -1/2, t is (1 - u/2)^2
        FormulaTestCase.value(
            params={"xi": -0.5, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=3.0,
            c=0.0,
            expected=-math.expm1(-0.25),
            rtol=1e-14,
        ),
        # -F(-1), past the support's lower end -2; at xi = 1/2, t is (1 + u/2)^-2
        FormulaTestCase.value(
            params={"xi": 0.5, "r": -1.0, "d1": 3.0, "d2": 0.5}, x=-3.0, c=0.0, expected=-math.exp(-4.0), rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"xi": -1.0, "r": -1.0, "d1": 0.5, "d2": 0.5}),  # xi <= -1
        FormulaTestCase.invalid(params={"xi": 0.5, "r": -3.0, "d1": 0.5, "d2": 0.5}),  # the root below the support
        FormulaTestCase.invalid(params={"xi": 0.5, "r": -1.0, "d1": -0.5, "d2": 0.5}),  # d1 < 0
        # the density at the root, exp(7 - e^7), below 2^-1000
        FormulaTestCase.invalid(params={"xi": 0.0, "r": -7.0, "d1": 0.5, "d2": 0.5}),
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"xi": 0.5, "r": 1.0, "d1": 1e-20, "d2": 1.0}),
        # f is about -2*10^-304 at the lower bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"xi": 0.0, "r": -6.55, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"xi": 0.5, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GeneralizedExtremeValueCDFPresentation(FormulaPresentation, formula=GeneralizedExtremeValueCDF):
    """This class declares what a reader sees of `GeneralizedExtremeValueCDF`."""

    param_presentations = (
        ParamPresentation(
            "xi",
            latex_symbol=r"\xi",
            meaning=(
                r"The shape. Above 0, the distribution starts at $\x = -1 / \param{xi}$, and $1 - \fn{F}$ falls only "
                r"as a power of $\x$. Below 0, the distribution ends at $\x = -1 / \param{xi}$. At 0, it has no end, "
                r"and $1 - \fn{F}$ falls exponentially."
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
            r"\fn{F}(\x)",
            r"\begin{cases} e^{-\fn{t}(\x)} & \text{if } 1 + \param{xi} \x > 0 \\ "
            r"0 & \text{if } 1 + \param{xi} \x \le 0 \text{ and } \param{xi} > 0 \\ "
            r"1 & \text{otherwise} \end{cases}",
        ),
    )
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The generalized extreme value CDF, shifted down by its value at the root. Depending on its shape, it leaves 0 "
        "at a finite point, reaches 1 at a finite point or does neither."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the generalized extreme value distribution, which describes the largest of many "
        r"values, such as the highest flood of a year.",
        r"For $\param{xi} \ne 0$, the support has 1 end, at $\x = -1 / \param{xi}$: its lower end for a positive "
        r"$\param{xi}$, and its upper end for a negative one. Past that end, which may lie inside the interval, "
        r"$\fn{F}$ is exactly 0 or 1.",
        ROOT_MOVES_BY_C_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        r"The ratio of the 2 values of $\fn{F}$ is $e^{z}$, with $z = e^{-w} (1 - e^{-v})$, $w = \ln(1 + \param{xi} "
        r"\param{r}) / \param{xi}$ and $$v = \ln\left(1 + \frac{\param{xi} \Delta}{1 + \param{xi} \param{r}}\right) / "
        r"\param{xi}.$$ At $\param{xi} = 0$, $w$ and $v$ take their limits $\param{r}$ and $\Delta$.",
        r"Where $z$ lies between -1 and 1, the difference is computed as $\fn{F}(\param{r}) (e^{z} - 1)$, with "
        r"$e^{z} - 1$ taken directly from $z$, which keeps full precision next to the root. Elsewhere, the 2 values of "
        r"$\fn{F}$ differ by more than a factor $e$, and they are subtracted.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
