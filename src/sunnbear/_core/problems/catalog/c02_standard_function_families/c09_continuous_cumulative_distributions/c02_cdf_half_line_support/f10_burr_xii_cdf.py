"""This formula is the Burr XII CDF minus its value at the root, ``F(u) - F(r)``, with ``F = 1 - (1 + u^beta)^-k``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_SUPPORT_END_NOTE,
    HIGHEST_LOG10_DISTANCE_ALONG_TAIL,
    INTERVAL_AROUND_ROOT_LATEX,
    LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    CDFParamConditions,
    CDFSupportEndParamConditions,
    check_distribution_param_tuple_validity,
    interval_around_root,
)
from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    HALF_LINE_POSITION_LATEX,
    shifted_or_stretched_position_and_offsets,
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
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsOrStretchesX
from sunnbear._core.utils.math_functions import (
    burr_xii_cdf,
    burr_xii_cdf_complement,
    burr_xii_cdf_difference,
    burr_xii_log_normalized_density,
)


class BurrXIICDFParamConditions(ParamConditionsEnum):
    """`BurrXIICDFParamConditions` holds the conditions on the parameters of `BurrXIICDF`."""

    BETA_AND_K_ARE_POSITIVE = r"$\param{beta} > 0$ and $\param{k} > 0$"


class BurrXIICDF(Formula):
    """`BurrXIICDF` is ``F(u) - F(r)``, with ``F(u) = 1 - (1 + u^beta)^-k``, the Burr XII CDF.

    ``beta`` and ``k`` are shapes: ``F`` rises as ``u^beta`` next to the support's end, and ``1 - F`` falls as
    ``u^(-beta*k)`` in its tail.

    `burr_xii_cdf_difference` computes ``F(u) - F(r)`` as a product whose factors keep their relative precision. The
    docstring of the category "Continuous cumulative distributions" describes the form and the other parameters.
    """

    number = (2, 9, 2, 10)
    name = "Burr XII CDF"
    stable_id = "l75dae6s"
    param_names = ("beta", "k", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (BurrXIICDFParamConditions, CDFParamConditions, CDFSupportEndParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, k: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(u) - F(r)`` with `burr_xii_cdf_difference`.

        Where ``u <= 0`` or ``u`` is infinite, ``F(u)`` is 0 or 1.
        """
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        if 0.0 < u < math.inf:
            return burr_xii_cdf_difference(u, offset, r, beta, k)
        elif u <= 0.0:
            return -burr_xii_cdf(r, beta, k)
        else:
            return burr_xii_cdf_complement(r, beta, k)

    def interval_bounds(self, beta: float, k: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes, 1 of each kind that the module `helpers` describes: body, lower tail, upper tail and step.

        The recipes set their own ranges and steps of ``d1`` and ``d2``, because `half_line_recipes` in the module
        `helpers` fixes those ranges and steps for each kind of recipe.
        """
        k_axis = ParamAxis("k", -10.0, 10.0, 0.25, ParamNotation.POW2)
        d1_axis_up_to_support_end = ParamAxis("d1", -2.0, 0.0, 0.05, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", -1.0, 3.0, 0.25, ParamNotation.POW2),
                    ParamAxis("k", -10.0, 10.0, 1.0, ParamNotation.POW2),
                    ParamAxis("r", -1.0, 1.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d1", -2.0, -0.5, 0.1, ParamNotation.POW10),
                    ParamAxis("d2", -2.0, -0.5, 0.1, ParamNotation.POW10),
                ),
                n_tuples=70,
                summary=(
                    "The interval is narrow, and over it the function ranges from nearly straight to strongly curved."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", 0.0, 4.0, 0.1, ParamNotation.POW2),
                    ParamAxis("k", -10.0, 10.0, 0.5, ParamNotation.POW2),
                    ParamAxis("r", -4.0, 0.0, 0.1, ParamNotation.POW10),
                    d1_axis_up_to_support_end,
                    ParamAxis("d2", -2.0, 1.0, 0.1, ParamNotation.POW10),
                ),
                n_tuples=90,
                summary=(
                    r"The root mostly lies in the left tail, up to far out, where the function grows as a power of "
                    r"$\x$. There, the higher that power, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", -1.0, 10.0, 0.1, ParamNotation.POW2),
                    k_axis,
                    ParamAxis("r", 0.0, 4.0, 0.05, ParamNotation.POW10),
                    d1_axis_up_to_support_end,
                    ParamAxis("d2", -2.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10),
                ),
                n_tuples=250,
                summary=(
                    r"The root mostly lies in the right tail, up to far out, where the function nears 1 as a power of "
                    r"$\x$. Wide intervals are harder. A root still further out hardly changes the difficulty. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", 0.0, 10.0, 0.1, ParamNotation.POW2),
                    k_axis,
                    ParamAxis("r", -1.0, 1.0, 0.05, ParamNotation.POW10),
                    ParamAxis("d1", -1.0, 0.0, 0.05, ParamNotation.POW10),
                    ParamAxis("d2", 0.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10),
                ),
                n_tuples=140,
                summary=(
                    "The interval ranges from moderately wide to so wide that many of the functions look like a step. "
                    "Wider intervals are harder. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
        )

    def check_param_tuple_validity(self, beta: float, k: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = BurrXIICDFParamConditions
        if not (beta > 0.0 and k > 0.0):
            return ParamTupleValidity.new_invalid(conditions.BETA_AND_K_ARE_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (beta, k, r, d1, d2),
                interval=self.interval_bounds(beta, k, r, d1, d2),
                is_cdf=True,
                log_density_at_root=burr_xii_log_normalized_density(r, beta, k),
                support=(0.0, math.inf),
            )

    test_cases = (
        # the root
        FormulaTestCase.value(
            params={"beta": 2.0, "k": 0.5, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0
        ),
        # F(2) - F(1) = 1/2^2 - 1/5^2, at c = 1, where u = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 0.5, "d2": 3.0}, x=4.0, c=1.0, expected=0.21, rtol=1e-14
        ),
        # F(3) - F(1) = 1/2^2 - 1/10^2, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 0.5, "d2": 3.0}, x=2.0, c=-1.0, expected=0.24, rtol=1e-14
        ),
        # -F(1) = 1/2^2 - 1, at the support's end
        FormulaTestCase.value(
            params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.0}, x=0.0, c=0.0, expected=-0.75, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"beta": 0.0, "k": 2.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # beta <= 0
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # k <= 0
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        # the density at the root, near 10^-500, below 2^-1000
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 2.0, "r": 1e100, "d1": 0.1, "d2": 0.1}),
        # the lower bound rounds to the root, where f is 0
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 2.0**-60, "d2": 0.5}),
        # the lower bound below 0
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),
        # f is about 8*10^-304 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"beta": 300.0, "k": 2.0, "r": 3.2, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(
            params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurrXIICDFPresentation(FormulaPresentation, formula=BurrXIICDF):
    """This class declares what a reader sees of `BurrXIICDF`."""

    param_presentations = (
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=r"The 1st shape: next to the support's end $\fn{F}$ rises as $\x^{\param{beta}}$.",
        ),
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning=(
                r"The 2nd shape: $1 - \fn{F}$ falls as $\x^{-\param{beta} \param{k}}$, so a larger $\param{k}$ makes "
                r"the tail lighter."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{F}(\x)", r"1 - \left(1 + \x^{\param{beta}}\right)^{-\param{k}}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The Burr XII CDF, which rises from 0 as a power of $\x$ and nears 1 as another power of $\x$, shifted down "
        "by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the Burr XII distribution with scale 1.",
        ROOT_MOVES_BY_C_NOTE,
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        r"With $v = \ln(1 + \Delta / \param{r})$ and $$s = \param{k} \ln\left(1 + \frac{\param{r}^{\param{beta}}}{1 + "
        r"\param{r}^{\param{beta}}} \left(e^{\param{beta} v} - 1\right)\right),$$ $f$ is computed as $(1 - "
        r"\fn{F}(\param{r})) \, (1 - e^{-s})$ for $s \ge 0$, and as $-(1 - \fn{F}(\tmp{u})) \, (1 - e^{s})$ for $s < "
        r"0$: products in which no 2 nearly equal values are subtracted.",
        r"$s$ equals $\param{k} \ln(q)$ with $q = (1 + \tmp{u}^{\param{beta}}) / (1 + \param{r}^{\param{beta}})$, "
        "written in a form that keeps full precision next to the root.",
        r"For $\param{r} > 1$, $\ln(q)$ is computed as $\param{beta} v$ plus the difference of $\ln(1 + "
        r"\tmp{u}^{-\param{beta}})$ and $\ln(1 + \param{r}^{-\param{beta}})$, so that no digits are lost at a large "
        r"$\param{beta}$.",
        CDF_SUPPORT_END_NOTE,
        r"At $\param{beta} = 1$, $\fn{F}(\x)$ is $1 - (1 + \x)^{-\param{k}}$, the CDF of the Lomax distribution.",
    )
    effect_of_c = ShiftsOrStretchesX()
