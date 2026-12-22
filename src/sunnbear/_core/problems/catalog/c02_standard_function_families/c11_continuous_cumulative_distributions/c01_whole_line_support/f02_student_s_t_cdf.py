"""This formula is the CDF of Student's t distribution minus its value at the root, ``F(x - c) - F(r)``."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    CDF_DIFFERENCE_NOTE,
    CDF_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    interval_around_root,
    is_distribution_param_tuple_valid,
)
from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamAxis, ParamNotation, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    offset_from_root,
    students_t_cdf_difference,
    students_t_log_normalized_density,
)

from .helpers import (
    HEAVY_TAILS_STEP_REMARK,
    SYMMETRIC_DISTRIBUTION_NOTE,
    WholeLineRecipeRemarks,
    WholeLineRecipeTupleCounts,
    WholeLineSideSpec,
    whole_line_recipes,
)


class StudentsTCDF(Formula):
    """`StudentsTCDF` is ``F(x - c) - F(r)``, with ``F`` the CDF of Student's t distribution.

    ``nu`` is the degrees of freedom: the density's tails fall as ``|y|^(-nu - 1)``, so the CDF approaches 0 and 1 as a
    power of ``|y|``. The category's docstring describes the form and the other parameters.
    """

    number = (2, 11, 1, 2)
    name = "Student's t CDF"
    stable_id = "a69f4xr7"
    param_names = ("nu", *ROOT_AND_DISTANCE_PARAM_NAMES)

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``F(r + u) - F(r)`` with `students_t_cdf_difference`, ``u`` the offset of ``x`` from the root."""
        return students_t_cdf_difference(offset_from_root(x, c, r), r, nu)

    def interval_bounds(self, nu: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 4 recipes left of the median; a presentation note gives where the tail recipe ends."""
        return whole_line_recipes(
            shape_axes=(ParamAxis("nu", -1.0, 2.5, 0.1, ParamNotation.POW10),),
            left=WholeLineSideSpec(
                tuple_counts=WholeLineRecipeTupleCounts(near_linear=100, body=66, tail=100, step=100),
                highest_log10_r_of_tail=1.5,
                remarks=WholeLineRecipeRemarks(
                    tail="Test problems get harder with lighter tails and wider intervals.",
                    step=HEAVY_TAILS_STEP_REMARK,
                ),
            ),
        )

    def is_param_tuple_valid(self, nu: float, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not nu > 0.0:
            return False
        else:
            return is_distribution_param_tuple_valid(
                self._compiled_formula(),
                (nu, r, d1, d2),
                interval=self.interval_bounds(nu, r, d1, d2),
                log_density_at_root=students_t_log_normalized_density(r, nu),
            )

    test_cases = (
        FormulaTestCase.value(params={"nu": 3.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # F(0) - F(-1) at nu = 1, the Cauchy CDF: arctan(1)/pi
        FormulaTestCase.value(
            params={"nu": 1.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, x=0.0, c=0.0, expected=0.25, rtol=1e-14
        ),
        # F(0) - F(-1) at nu = 2, with F(y) = 1/2 + y/(2*sqrt(2 + y^2)): 1/(2*sqrt(3))
        FormulaTestCase.value(
            params={"nu": 2.0, "r": -1.0, "d1": 1.0, "d2": 1.5},
            x=0.5,
            c=0.5,
            expected=0.5 / math.sqrt(3.0),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"nu": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5}),
        FormulaTestCase.invalid(params={"nu": 3.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.interval_bounds(params={"nu": 3.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class StudentsTCDFPresentation(FormulaPresentation, formula=StudentsTCDF):
    """This class declares what a reader sees of `StudentsTCDF`."""

    param_presentations = (
        ParamPresentation(
            "nu", latex_symbol=r"\nu", meaning=r"The degrees of freedom: power tails $|\x|^{-\param{nu}}$."
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\frac{1}{2} + \frac{\operatorname{sgn}(\x)}{2} \left(1 - I_{\param{nu} / (\param{nu} + \x^2)}"
            r"\left(\frac{\param{nu}}{2}, \frac{1}{2}\right)\right)",
        ),
        (r"\tmp{u}", r"\x - \c - \param{r}"),
    )
    expression = r"\fn{F}(\param{r} + \tmp{u}) - \fn{F}(\param{r})"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"The CDF of Student's t distribution, with power tails that fall off as $|\x|^{-\param{nu}}$, shifted down "
        "by its value at the root."
    )
    notes = (
        r"$\fn{F}$ is the CDF of Student's t distribution, and $I$ the regularized incomplete beta function.",
        CDF_DIFFERENCE_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        SYMMETRIC_DISTRIBUTION_NOTE,
        r"Named cases on the axis of $\param{nu}$: the Cauchy CDF at $\param{nu} = 1$, which also has its own "
        r"formula because a reader looks for it by name; the normal CDF is the limit of a large $\param{nu}$, and "
        r"has its own formula too.",
        r"The tail recipe's $|\param{r}|$ ends at $10^{1.5}$; from about $10^{0.5}$ on, the test problems' "
        r"difficulty hardly rises with $|\param{r}|$, except for light tails, at a large $\param{nu}$.",
    )
    param_conditions = (r"$\param{nu} > 0$", *CDF_PARAM_CONDITIONS)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
