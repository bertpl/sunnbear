"""This formula is the generalized normal CDF minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_DIFFERENCE_NOTE,
    INTERVAL_AROUND_ROOT_LATEX,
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
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    generalized_normal_cdf_difference,
    generalized_normal_log_normalized_density,
    offset_from_root,
)

from .helpers import (
    HEAVY_TAILS_STEP_REMARK,
    SYMMETRIC_DISTRIBUTION_NOTE,
    WholeLineRecipeRemarks,
    WholeLineRecipeTupleCounts,
    WholeLineSideSpec,
    whole_line_recipes,
)


class GeneralizedNormalCDFParamConditions(ParamConditionsEnum):
    """`GeneralizedNormalCDFParamConditions` holds the conditions on the parameters of `GeneralizedNormalCDF`."""

    BETA_IS_POSITIVE = r"$\param{beta} > 0$"


class GeneralizedNormalCDF(Formula):
    """`GeneralizedNormalCDF` is ``F(x - c) - F(r)``, with ``F`` the CDF of the density ``exp(-|u|^beta)``, normalized.

    ``beta`` is the exponent of the density:

    - below 1, a cusp at the mode;
    - the Laplace density at 1;
    - the normal density at 2;
    - a flat top as it grows, over which the CDF rises nearly straight.

    The category's docstring describes the form and the other parameters.
    """

    number = (2, 9, 1, 7)
    name = "Generalized normal CDF"
    stable_id = "wo4aaczt"
    param_names = ("beta", *ROOT_AND_DISTANCE_PARAM_NAMES)
    param_conditions = (GeneralizedNormalCDFParamConditions, CDFParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, beta: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(x - c) - F(r)`` with `generalized_normal_cdf_difference`."""
        return generalized_normal_cdf_difference(offset_from_root(x, c, r), r, beta)

    def interval_bounds(self, beta: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes left of the median.

        A presentation note gives why the axis of beta ends lower in the near-linear and body recipes.
        """
        return whole_line_recipes(
            shape_axes=(ParamAxis("beta", -3.0, 8.0, 0.1, ParamNotation.POW2),),
            shape_axes_next_to_origin=(ParamAxis("beta", -3.0, 2.5, 0.1, ParamNotation.POW2),),
            left=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=125, body=83, tail=125, step=250),
                remarks=WholeLineRecipeRemarks(
                    near_linear="The interval is so narrow that the CDF is nearly straight. Distributions with a very "
                    "flat-topped density are left out, because their CDF would be almost exactly straight over the "
                    "interval.",
                    body="Over the interval, the CDF ranges from nearly straight to clearly curved. Distributions with "
                    "a very flat-topped density are left out, because their CDF would be almost exactly straight in "
                    "most test problems.",
                    tail="Test problems get harder with lighter tails.",
                    step=HEAVY_TAILS_STEP_REMARK,
                ),
            ),
        )

    def check_param_tuple_validity(self, beta: float, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = GeneralizedNormalCDFParamConditions
        if not beta > 0.0:
            return ParamTupleValidity.new_invalid(conditions.BETA_IS_POSITIVE)
        else:
            return check_distribution_param_tuple_validity(
                self._compiled_formula(),
                (beta, r, d1, d2),
                interval=self.interval_bounds(beta, r, d1, d2),
                is_cdf=True,
                log_density_at_root=generalized_normal_log_normalized_density(r, beta),
            )

    test_cases = (
        FormulaTestCase.value(params={"beta": 3.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # F(0) - F(-1) at beta = 2, the normal CDF at scale 1/sqrt(2): erf(1)/2
        FormulaTestCase.value(
            params={"beta": 2.0, "r": -1.0, "d1": 1.0, "d2": 1.5},
            x=0.0,
            c=0.0,
            expected=0.5 * math.erf(1.0),
            rtol=1e-14,
        ),
        # F(1) - F(-1) at beta = 1, the Laplace CDF, across the mode: 1 - e^-1
        FormulaTestCase.value(
            params={"beta": 1.0, "r": -1.0, "d1": 1.0, "d2": 2.5},
            x=1.5,
            c=0.5,
            expected=-math.expm1(-1.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"beta": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5}),
        FormulaTestCase.invalid(params={"beta": 3.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        # the density at the root, about e^-900, below 2^-1000
        FormulaTestCase.invalid(params={"beta": 2.0, "r": -30.0, "d1": 0.5, "d2": 0.5}),
        # the lower bound rounds to the root
        FormulaTestCase.invalid(params={"beta": 3.0, "r": -1.5, "d1": 1e-20, "d2": 0.5}),
        # f is about -3*10^-303 at the lower bound and 3*10^-303 at the upper bound, closer to 0 than 2^-1000
        FormulaTestCase.invalid(params={"beta": 3.0, "r": 1e-302, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.interval_bounds(params={"beta": 3.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GeneralizedNormalCDFPresentation(FormulaPresentation, formula=GeneralizedNormalCDF):
    """This class declares what a reader sees of `GeneralizedNormalCDF`."""

    param_presentations = (
        ParamPresentation(
            "beta",
            latex_symbol=r"\beta",
            meaning="The exponent of the density: below 1, a cusp at the mode; as it grows, a flat top.",
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\frac{1}{2} + \frac{\operatorname{sgn}(\x)}{2} P\left(\frac{1}{\param{beta}}, "
            r"|\x|^{\param{beta}}\right)",
        ),
    )
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        "The generalized normal CDF, whose slope peaks in a cusp, a rounded top or a flat top, depending on the "
        "exponent, shifted down by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of the generalized normal distribution, whose density is proportional to "
        r"$e^{-|\x|^{\param{beta}}}$, and $P$ the regularized lower incomplete gamma function.",
        ROOT_MOVES_BY_C_NOTE,
        CDF_DIFFERENCE_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        r"Where $\param{r}$ and $\param{r} + \Delta$ lie on the same side of 0, the integral is taken in the variable "
        r"$\ln(|\x|)$, so that the density's cusp at 0 never lies inside it.",
        r"Where 0 lies between $\param{r}$ and $\param{r} + \Delta$, the difference is the sum of the part left of 0 "
        r"and the part right of 0, which do not cancel.",
        SYMMETRIC_DISTRIBUTION_NOTE,
        r"Named cases on the axis of $\param{beta}$: the Laplace CDF at $\param{beta} = 1$ and the normal CDF, at "
        r"scale $1 / \sqrt{2}$, at $\param{beta} = 2$; both also have their own formula.",
        r"$\param{beta}$ ends at $2^{2.5}$ in the near-linear and body recipes, and at $2^{8}$ in the others.",
        r"The near-linear and body recipes stop lower because, from $\param{beta} = 2^{3}$ on, the flat top of the "
        r"density makes the CDF exactly straight in float64 next to the median; validation then rejects as straight "
        r"every near-linear test problem and most test problems of the body recipe.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
