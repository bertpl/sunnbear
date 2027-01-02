"""This formula is the Burr XII density minus its value at the root, ``p(u) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    HIGHEST_LOG10_DISTANCE_ALONG_TAIL,
    INTERVAL_AROUND_ROOT_LATEX,
    LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    DensityParamConditions,
    DensityPoleParamConditions,
    DensitySupportEndParamConditions,
    check_distribution_param_tuple_validity,
    density_difference,
    density_difference_off_support,
    interval_around_root,
    log_density_ratio_note,
    power_limit_at_end,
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
from sunnbear._core.utils.math_functions import burr_xii_log_density, burr_xii_log_density_ratio


class BurrXIIDensityParamConditions(ParamConditionsEnum):
    """`BurrXIIDensityParamConditions` holds the conditions on the parameters of `BurrXIIDensity`."""

    BETA_AND_K_ARE_POSITIVE = r"$\param{beta} > 0$ and $\param{k} > 0$"


class BurrXIIDensity(Formula):
    """`BurrXIIDensity` is ``p(u) - p(r)``, with ``p(u) = u^(beta - 1)/(1 + u^beta)^(k + 1)``, the Burr XII density.

    ``beta`` and ``k`` are shapes: ``p`` behaves as ``u^(beta - 1)`` next to the support's end, a pole for ``beta < 1``,
    and as ``u^(-beta*k - 1)`` in its tail. The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 2, 10)
    name = "Burr XII density"
    stable_id = "iw6v176w"
    param_names = ("beta", "k", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (
        BurrXIIDensityParamConditions,
        DensityParamConditions,
        DensitySupportEndParamConditions,
        DensityPoleParamConditions,
    )

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, k: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(u) - p(r)`` as ``p(r)*expm1(D)``, and at or past the support's end from the limit of ``p``."""
        u, _, offset = shifted_or_stretched_position_and_offsets(x, c, r, math.inf)
        log_density_at_root = burr_xii_log_density(r, beta, k)
        if 0.0 < u < math.inf:
            return density_difference(
                log_density_at_root,
                burr_xii_log_density(u, beta, k),
                burr_xii_log_density_ratio(u, offset, r, beta, k),
            )
        else:
            # p tends to 0 at u = inf, which u reaches when x - c overflows
            return density_difference_off_support(u == 0.0, power_limit_at_end(beta - 1.0), log_density_at_root)

    def interval_bounds(self, beta: float, k: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*r, r + d2*r]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: 2 with the lower bound at the support's end, 1 in the right tail, and 1 next to the pole.

        With the bound at the support's end, ``beta`` is at least 1, so that the density has no pole on the bound.
        In the recipe next to the pole, ``beta`` is at most 1, and at ``beta = 1`` the density starts at a finite value.

        The recipes are written out here, because `half_line_recipes` in the module `helpers` has no recipe next to the
        pole, and none for the densities that only fall from a finite value.
        """
        k_axis = ParamAxis("k", -10.0, 10.0, 0.25, ParamNotation.POW2)
        d1_axis_at_support_end = ParamAxis("d1", 1.0, 1.0, 1.0)
        d2_axis_up_to_far_into_tail = ParamAxis("d2", -2.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", 1.0, 1.0, 1.0),
                    k_axis,
                    ParamAxis("r", -2.0, 2.0, 0.05, ParamNotation.POW10),
                    d1_axis_at_support_end,
                    ParamAxis("d2", 0.0, HIGHEST_LOG10_DISTANCE_ALONG_TAIL, 0.2, ParamNotation.POW10),
                ),
                n_tuples=100,
                summary=(
                    "The Lomax density, the shifted form of the Pareto density, which only falls. The interval starts "
                    "at 0, and reaches up to extremely far into the tail. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", 0.0, 10.0, 0.1, ParamNotation.POW2),
                    k_axis,
                    ParamAxis("r", -2.0, 0.0, 0.05, ParamNotation.POW10),
                    d1_axis_at_support_end,
                    ParamAxis("d2", -2.0, 2.0, 0.1, ParamNotation.POW10),
                ),
                n_tuples=120,
                summary=(
                    "The interval starts at 0, from where most of the densities rise; a few only fall. Test problems "
                    "get harder as the density is flatter at 0."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", -1.0, 10.0, 0.1, ParamNotation.POW2),
                    k_axis,
                    ParamAxis("r", 0.0, 4.0, 0.05, ParamNotation.POW10),
                    ParamAxis("d1", -2.0, 0.0, 0.05, ParamNotation.POW10),
                    d2_axis_up_to_far_into_tail,
                ),
                n_tuples=290,
                summary=(
                    r"The root lies mostly right of the maximum, up to far out in a tail that falls as a power of "
                    r"$\x$. Wide intervals are harder. A root still further out hardly changes the difficulty. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("beta", 0.0, 1.0, 0.05),
                    k_axis,
                    ParamAxis("r", -2.0, 2.0, 0.1, ParamNotation.POW10),
                    ParamAxis("d1", 0.5, 1.0, 0.01),
                    d2_axis_up_to_far_into_tail,
                ),
                n_tuples=130,
                summary=(
                    "The density only falls, in most test problems from a pole at 0. The interval starts right of the "
                    "pole, up to very close to it. "
                    f"{LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK}"
                ),
            ),
        )

    def check_param_tuple_validity(self, beta: float, k: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = BurrXIIDensityParamConditions
        if not (beta > 0.0 and k > 0.0):
            return ParamTupleValidity.new_invalid(conditions.BETA_AND_K_ARE_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (beta, k, r, d1, d2),
                interval=self.interval_bounds(beta, k, r, d1, d2),
                log_density_at_root=burr_xii_log_density(r, beta, k),
                support=(0.0, math.inf),
                has_pole_at_lower_end=beta < 1.0,
            )

    test_cases = (
        # the root
        FormulaTestCase.value(
            params={"beta": 2.0, "k": 0.5, "r": 1.5, "d1": 0.5, "d2": 1.0}, x=2.0, c=0.5, expected=0.0
        ),
        # p(2) - p(1) = 2/5^3 - 1/2^3, at c = 1, where u = x*r/(r + c) = 4/2
        FormulaTestCase.value(
            params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=4.0,
            c=1.0,
            expected=2.0 / 125.0 - 1.0 / 8.0,
            rtol=1e-14,
        ),
        # p(3) - p(1) = 3/10^3 - 1/2^3, at c = -1, where u = x - c
        FormulaTestCase.value(
            params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 0.5, "d2": 3.0},
            x=2.0,
            c=-1.0,
            expected=3.0 / 1000.0 - 1.0 / 8.0,
            rtol=1e-14,
        ),
        # p(0) - p(1) = 1 - 1/2^4 at beta = 1, at the support's end, where p takes its limit
        FormulaTestCase.value(
            params={"beta": 1.0, "k": 3.0, "r": 1.0, "d1": 1.0, "d2": 1.0},
            x=0.0,
            c=0.0,
            expected=15.0 / 16.0,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"beta": 0.0, "k": 2.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # beta <= 0
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 0.0, "r": 1.0, "d1": 0.5, "d2": 0.5}),  # k <= 0
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 0.0, "d2": 0.5}),  # d1 <= 0
        # the level, near 10^-500, below 2^-1000
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 2.0, "r": 1e100, "d1": 0.1, "d2": 0.1}),
        # the 2nd root, near 0.7, inside
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 2.0, "r": 0.25, "d1": 0.5, "d2": 8.0}),
        # the lower bound below 0
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 1.5, "d2": 0.5}),
        # the bound on the pole at 0
        FormulaTestCase.invalid(params={"beta": 0.5, "k": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.0}),
        # f is about -5*10^-302 at the lower bound and 5*10^-302 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"beta": 2.0, "k": 0.5, "r": 1e-301, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(
            params={"beta": 2.0, "k": 2.0, "r": 1.0, "d1": 1.0, "d2": 1.5}, expected=(0.0, 2.5)
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurrXIIDensityPresentation(FormulaPresentation, formula=BurrXIIDensity):
    """This class declares what a reader sees of `BurrXIIDensity`."""

    param_presentations = (
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning=(
                r"The 1st shape: next to the support's end $\fn{p}$ behaves as $\x^{\param{beta} - 1}$, a pole for "
                r"$\param{beta} < 1$."
            ),
        ),
        ParamPresentation(
            "k",
            latex_symbol="k",
            meaning=(
                r"The 2nd shape: the tail falls as $\x^{-\param{beta} \param{k} - 1}$, so a larger $\param{k}$ makes "
                r"it lighter."
            ),
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\frac{\x^{\param{beta} - 1}}{\left(1 + \x^{\param{beta}}\right)^{\param{k} + 1}}"),
        (r"\tmp{u}", HALF_LINE_POSITION_LATEX),
    )
    expression = r"\fn{p}(\tmp{u}) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The Burr XII density, used for incomes and insurance claims, shifted down by its value at the root. Depending "
        r"on its 1st shape, it has a pole at 0, only falls or is a skewed bell. Its tail falls as a power of $\x$."
    )
    notes = (
        r"$\fn{p}$ is the density of the Burr XII distribution with scale 1, without its normalizing constant "
        r"$\param{beta} \param{k}$.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"(\param{beta} - 1) v - (\param{k} + 1) \ln\left(1 + \frac{\param{r}^{\param{beta}}}{1 + "
            r"\param{r}^{\param{beta}}} \left(e^{\param{beta} v} - 1\right)\right)",
            symbol_definitions=((r"v", r"\ln\left(1 + \frac{\Delta}{\param{r}}\right)"),),
        ),
        SHIFTS_OR_STRETCHES_X_NOTE,
        SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
        SUPPORT_END_NOTE,
        r"The 2nd term of $D$ is $-(\param{k} + 1) \ln(q)$ with $q = (1 + \tmp{u}^{\param{beta}}) / (1 + "
        r"\param{r}^{\param{beta}})$, written in a form that keeps full precision next to the root.",
        r"For $\param{r} > 1$, the 2 terms of $D$ would nearly cancel at a large $\param{beta}$ and a small "
        r"$\param{k}$. There, $\ln(1 + \tmp{u}^{\param{beta}})$ is computed as $\param{beta} \ln(\tmp{u}) + \ln(1 + "
        r"\tmp{u}^{-\param{beta}})$, and the terms in $\param{beta} v$ are combined before they are rounded.",
        r"At $\param{beta} = 1$, $\fn{p}(\x)$ is $1 / (1 + \x)^{\param{k} + 1}$, the density of the Lomax distribution "
        r"without its normalizing constant $\param{k}$.",
    )
    effect_of_c = ShiftsOrStretchesX()
