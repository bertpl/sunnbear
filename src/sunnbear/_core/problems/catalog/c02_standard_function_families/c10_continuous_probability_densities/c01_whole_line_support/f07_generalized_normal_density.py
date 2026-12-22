"""This formula is the generalized normal density minus its value at the root, ``p(x - c) - p(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    DENSITY_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    LOG_DENSITY_RATIO_NOTE,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    density_difference,
    interval_around_root,
    is_distribution_param_tuple_valid,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamAxis, ParamNotation, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    generalized_normal_log_density,
    generalized_normal_log_density_ratio,
    offset_from_root,
)

from .helpers import SYMMETRIC_DENSITY_NOTE, WholeLineSideSpec, whole_line_recipes


class GeneralizedNormalDensity(Formula):
    """`GeneralizedNormalDensity` is ``p(x - c) - p(r)``, with ``p(y) = exp(-|y|^beta)``.

    ``beta`` is the exponent:

    - a cusp below 1;
    - the Laplace density at 1;
    - the normal density at 2;
    - a flat top as it grows.

    The category's docstring describes the form and the other parameters.
    """

    number = (2, 10, 1, 7)
    name = "Generalized normal density"
    stable_id = "mvd3ehh0"
    param_names = ("beta", *ROOT_AND_DISTANCE_PARAM_NAMES)

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        return density_difference(
            generalized_normal_log_density(r, beta),
            generalized_normal_log_density(r + u, beta),
            generalized_normal_log_density_ratio(u, r, beta),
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
                n_tuples_before_origin=300,
                n_tuples_past_origin=900,
                remark_before_origin=remark,
                remark_past_origin=remark,
            ),
        )

    def is_param_tuple_valid(self, beta: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not beta > 0.0:
            return False
        else:
            log_density_at_root = generalized_normal_log_density(r, beta)
            return is_distribution_param_tuple_valid(
                self._compiled_formula(),
                (beta, r, d1, d2),
                interval=self.interval_bounds(beta, r, d1, d2),
                log_density_at_root=log_density_at_root,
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
    definitions = (
        (r"\fn{p}(\x)", r"e^{-|\x|^{\param{beta}}}"),
        (r"\tmp{u}", r"\x - \c - \param{r}"),
        (r"\tmp{\delta}", r"|\param{r} + \tmp{u}| - |\param{r}|"),
        (
            r"\tmp{D}",
            r"-|\param{r}|^{\param{beta}} \left(\left(1 + \frac{\tmp{\delta}}{|\param{r}|}\right)^{\param{beta}} "
            r"- 1\right)",
        ),
    )
    expression = r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The generalized normal density, a bell with a cusp, a rounded top or a flat top by its exponent, shifted "
        r"down by its value at the root, which lies on a flank."
    )
    notes = (
        r"$\fn{p}$ is the density of the generalized normal distribution without its normalizing constant.",
        LOG_DENSITY_RATIO_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        r"Where $(1 + \tmp{\delta} / |\param{r}|)^{\param{beta}} > e$, away from the root, $\tmp{D}$ is the "
        r"difference of the 2 logarithms.",
        SYMMETRIC_DENSITY_NOTE,
        r"Named cases on the axis of $\param{beta}$: the Laplace density at 1 and the normal density at 2, each "
        r"also a formula of its own.",
        r"$\param{beta}$ ends at $2^{8}$, which keeps the flat top in float64 for every $\param{r}$.",
    )
    param_conditions = (r"$\param{beta} > 0$", *DENSITY_PARAM_CONDITIONS)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
