"""This formula is the generalized normal density minus its value at the root, ``p(x - c) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    DensityParamConditions,
    DensityRootAwayFromOriginParamConditions,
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
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    generalized_normal_log_density,
    generalized_normal_log_density_ratio,
    offset_from_root,
)

from .helpers import SYMMETRIC_DENSITY_NOTE, WholeLineSideSpec, whole_line_recipes


class GeneralizedNormalDensityParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `GeneralizedNormalDensity`."""

    BETA_IS_POSITIVE = r"$\param{beta} > 0$"
    FUNCTION_IS_NONZERO_NEAR_MODE = (
        r"$|\param{r}|^{\param{beta}} \ge 2^{-1000}$, because $|\param{r}|^{\param{beta}}$ is about the largest value "
        "of $f$ between the root and the mode, which would underflow to 0"
    )


class GeneralizedNormalDensity(Formula):
    """`GeneralizedNormalDensity` is ``p(x - c) - p(r)``, with ``p(u) = exp(-|u|^beta)``.

    ``beta`` is the exponent:

    - a cusp below 1;
    - the Laplace density at 1;
    - the normal density at 2;
    - a flat top as it grows.

    The category's docstring describes the form and the other parameters.
    """

    number = (2, 8, 1, 7)
    name = "Generalized normal density"
    stable_id = "mvd3ehh0"
    param_names = ("beta", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (
        GeneralizedNormalDensityParamConditions,
        DensityParamConditions,
        DensityRootAwayFromOriginParamConditions,
    )

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        offset = offset_from_root(x, c, r)
        return density_difference(
            generalized_normal_log_density(r, beta),
            generalized_normal_log_density(r + offset, beta),
            generalized_normal_log_density_ratio(offset, r, beta),
        )

    def interval_bounds(self, beta: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank."""
        remark = "Test problems get harder as the density goes from a cusp to a flat top."
        return whole_line_recipes(
            shape_axes=(ParamAxis("beta", -3.0, 8.0, 0.05, ParamNotation.POW2),),
            left=WholeLineSideSpec(
                n_tuples_before_origin=260,
                n_tuples_past_origin=400,
                remark_before_origin=remark,
                remark_past_origin=remark,
            ),
        )

    def check_param_tuple_validity(self, beta: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GeneralizedNormalDensityParamConditions
        log_density_at_root = generalized_normal_log_density(r, beta)  # -|r|^beta
        if not beta > 0.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_POSITIVE)
        elif not -log_density_at_root >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_NEAR_MODE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (beta, r, d1, d2),
                interval=self.interval_bounds(beta, r, d1, d2),
                log_density_at_root=log_density_at_root,
                needs_root_away_from_origin=True,
            )

    test_cases = (
        FormulaTestCase.value(params={"beta": 3.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # p(0) - p(-1) at beta = 3: 1 - e^-1
        FormulaTestCase.value(
            params={"beta": 3.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, x=0.0, c=0.0, expected=-math.expm1(-1.0), rtol=1e-14
        ),
        # p(-2) - p(-1) at beta = 3, with x - c = -2
        FormulaTestCase.value(
            params={"beta": 3.0, "r": -1.0, "d1": 2.0, "d2": 1.5},
            x=-1.5,
            c=0.5,
            expected=math.exp(-8.0) - math.exp(-1.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"beta": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5}),
        FormulaTestCase.invalid(params={"beta": 3.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"beta": 3.0, "r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        # the density at the root is below 2^-1000
        FormulaTestCase.invalid(params={"beta": 50.0, "r": -1.5, "d1": 1.0, "d2": 0.5}),
        # |r|^beta = 10^-310, which is subnormal
        FormulaTestCase.invalid(params={"beta": 310.0, "r": -0.1, "d1": 10.0, "d2": 0.5}),
        # |r|^beta = 10^-301 is large enough, but p(r + d2*|r|) - p(r) = 3*10^-303 is not
        FormulaTestCase.invalid(params={"beta": 301.0, "r": -0.1, "d1": 10.0, "d2": 1e-4}),
        # the root closer to 0 than 10^-6
        FormulaTestCase.invalid(params={"beta": 3.0, "r": -9e-7, "d1": 1e6, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"beta": 3.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GeneralizedNormalDensityPresentation(FormulaPresentation, formula=GeneralizedNormalDensity):
    """This class declares what a reader sees of `GeneralizedNormalDensity`."""

    param_presentations = (
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning="The exponent: a flat top as it grows, a cusp at the mode below 1.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = ((r"\fn{p}(\x)", r"e^{-|\x|^{\param{beta}}}"),)
    expression = r"\fn{p}(\x - \c) - \fn{p}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The generalized normal density, a bell with a cusp, a rounded top or a flat top by its exponent, shifted "
        r"down by its value at the root, which lies on a flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the generalized normal distribution without its normalizing constant.",
        ROOT_MOVES_BY_C_NOTE,
        log_density_ratio_note(
            r"-|\param{r}|^{\param{beta}} \left(\left(1 + \frac{\delta}{|\param{r}|}\right)^{\param{beta}} - 1\right)",
            symbol_definitions=((r"\delta", r"|\param{r} + \Delta| - |\param{r}|"),),
        ),
        OFFSET_FROM_ROOT_NOTE,
        r"Where $(1 + \delta / |\param{r}|)^{\param{beta}} > e$, away from the root, $D$ is computed as the difference "
        r"of the logarithms of the 2 values of $\fn{p}$.",
        SYMMETRIC_DENSITY_NOTE,
        r"Named cases on the axis of $\param{beta}$: the Laplace density at 1 and the normal density at 2, each also a "
        r"formula of its own.",
        r"$\param{beta}$ ends at $2^{8}$. There, the conditions allow only $|\param{r}|$ between about 0.26 and 1.03, "
        r"a range that gets narrower as $\param{beta}$ grows.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
