"""This formula is Student's t density minus its value at the root, ``p(x - c) - p(r)``."""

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
from sunnbear._core.utils.math_functions import offset_from_root, students_t_log_density, students_t_log_density_ratio

from .helpers import (
    HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK,
    SYMMETRIC_DENSITY_NOTE,
    WholeLineSideSpec,
    whole_line_recipes,
)


class StudentsTDensity(Formula):
    """`StudentsTDensity` is ``p(x - c) - p(r)``, with ``p(y) = (1 + y^2/nu)^(-(nu + 1)/2)``.

    ``nu`` is the degrees of freedom: the tails fall as ``|y|^(-nu - 1)``. The category's docstring describes the form
    and the other parameters.
    """

    number = (2, 10, 1, 2)
    name = "Student's t density"
    stable_id = "psia9eds"
    param_names = ("nu", *ROOT_AND_DISTANCE_PARAM_NAMES)

    @staticmethod
    def parametrized_fun(x: float, c: float, nu: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``p(x - c) - p(r)`` as ``p(r)*expm1(D)``."""
        u = offset_from_root(x, c, r)
        return density_difference(
            students_t_log_density(r, nu), students_t_log_density(r + u, nu), students_t_log_density_ratio(u, r, nu)
        )

    def interval_bounds(self, nu: float, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1*|r|, r + d2*|r|]``."""
        return interval_around_root(r, d1, d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the 2 recipes of the left flank."""
        return whole_line_recipes(
            shape_axes=(ParamAxis("nu", -1.0, 2.5, 0.02, ParamNotation.POW10),),
            left=WholeLineSideSpec(
                n_tuples_before_origin=200,
                n_tuples_past_origin=300,
                remark_before_origin=HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK,
                remark_past_origin=HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK,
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
                log_density_at_root=students_t_log_density(r, nu),
            )

    test_cases = (
        FormulaTestCase.value(params={"nu": 3.0, "r": -1.5, "d1": 1.0, "d2": 0.5}, x=-1.0, c=0.5, expected=0.0),
        # p(0) - p(-1) at nu = 1, the Cauchy density: 1 - 1/2
        FormulaTestCase.value(params={"nu": 1.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, x=0.0, c=0.0, expected=0.5),
        # p(-3) - p(-1) at nu = 3: (1 + 3)^-2 - (1 + 1/3)^-2
        FormulaTestCase.value(
            params={"nu": 3.0, "r": -1.0, "d1": 3.0, "d2": 1.5},
            x=-2.5,
            c=0.5,
            expected=1.0 / 16.0 - 9.0 / 16.0,
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"nu": 0.0, "r": -1.0, "d1": 1.0, "d2": 1.5}),
        FormulaTestCase.invalid(params={"nu": 3.0, "r": -1.0, "d1": -0.5, "d2": 1.5}),  # d1 < 0
        FormulaTestCase.invalid(params={"nu": 3.0, "r": -1.0, "d1": 1.0, "d2": 3.0}),  # the 2nd root, at 1, inside
        FormulaTestCase.interval_bounds(params={"nu": 3.0, "r": -1.0, "d1": 1.0, "d2": 1.5}, expected=(-2.0, 0.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class StudentsTDensityPresentation(FormulaPresentation, formula=StudentsTDensity):
    """This class declares what a reader sees of `StudentsTDensity`."""

    param_presentations = (
        ParamPresentation(
            "nu", latex_symbol=r"\nu", meaning=r"The degrees of freedom: power tails $|\x|^{-\param{nu} - 1}$."
        ),
        *ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    )
    definitions = (
        (r"\fn{p}(\x)", r"\left(1 + \frac{\x^2}{\param{nu}}\right)^{-(\param{nu} + 1)/2}"),
        (r"\tmp{u}", r"\x - \c - \param{r}"),
        (
            r"\tmp{D}",
            r"-\frac{\param{nu} + 1}{2} \ln\left(1 + \frac{\tmp{u} (2 \param{r} + \tmp{u})}"
            r"{\param{nu} + \param{r}^2}\right)",
        ),
    )
    expression = r"\fn{p}(\param{r}) \left(e^{\tmp{D}} - 1\right)"
    interval = INTERVAL_AROUND_ROOT_LATEX
    summary = (
        r"Student's t density, a bell with power tails, shifted down by its value at the root, which lies on a "
        r"flank."
    )
    notes = (
        r"$\fn{p}$ is the density of Student's t distribution without its normalizing constant.",
        LOG_DENSITY_RATIO_NOTE,
        OFFSET_FROM_ROOT_NOTE,
        SYMMETRIC_DENSITY_NOTE,
        r"Named cases on the axis of $\param{nu}$: the Cauchy density at $\param{nu} = 1$, which also has its own "
        r"formula because a reader looks for it by name; the normal density is the limit of a large "
        r"$\param{nu}$, and has its own formula too.",
        r"$\param{nu}$ ends at $10^{2.5}$, where the test problems' difficulty stops rising.",
    )
    param_conditions = (r"$\param{nu} > 0$", *DENSITY_PARAM_CONDITIONS)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
