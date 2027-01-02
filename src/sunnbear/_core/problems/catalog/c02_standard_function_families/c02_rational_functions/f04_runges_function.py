"""This formula is Runge's function minus its value at the root, ``F(x - c) - F(r)`` with ``F(x) = 1/(1 + 25*x^2)``."""

from sunnbear._core.problems.catalog.presentation_notes import (
    c_range_too_narrow_reason,
    offset_from_root_note,
    root_moves_by_c_note,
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
from sunnbear._core.utils.math_functions import cauchy_density_difference, offset_from_root

# For a root closer to the crest than this, candidate validation finds no usable range of ``c``.
_LOWEST_R = 2.0**-20


class RungesFunctionParamConditions(ParamConditionsEnum):
    """`RungesFunctionParamConditions` holds the conditions on the parameters of `RungesFunction`."""

    ROOT_LIES_BETWEEN_CREST_AND_UPPER_BOUND = (
        r"$0 < \param{r} < \param{b}$, so that the root lies right of the crest and inside the interval"
    )
    ROOT_IS_AWAY_FROM_CREST = (
        rf"$\param{{r}} \ge 2^{{-20}}$, so that the root lies away from the crest, {c_range_too_narrow_reason()}"
    )
    LOWER_BOUND_LIES_BETWEEN_BOTH_ROOTS = (
        r"$-1 < \param{d1} < 1$, so that the lower bound lies left of the root and right of the function's 2nd root, "
        r"which lies at $-\param{r}$ for $\c = 0$"
    )


class RungesFunction(Formula):
    """`RungesFunction` is ``F(x - c) - F(r)`` on ``[-d1*r, b]``, with Runge's function ``F(x) = 1/(1 + 25*x^2)``.

    ``F`` is the classical example of a function on which polynomial interpolation at evenly spaced x-values fails. It
    is a bell with its crest at 0 and slowly falling flanks, which decay as ``1/(25*x^2)``. It is always positive, so
    it has no root of its own.

    - ``r`` is the root at ``c = 0``, at least 2^-20. It is also the root's distance to the crest.
    - ``d1`` is the distance from the crest to the lower bound at ``c = 0``, as a multiple of ``r``. A negative ``d1``
      puts the lower bound right of the crest. ``d1`` lies between -1 and 1, so that the interval holds the root ``r``,
      but not the 2nd root, at ``-r``, where ``F`` takes the value ``F(r)`` too.
    - ``b`` is the upper bound of the interval, above ``r``.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    References:
        - Epperson, J. F. (1987). On the Runge example. The American Mathematical Monthly 94(4), 329-341.
          https://doi.org/10.1080/00029890.1987.12000642
    """

    number = (2, 2, 4)
    name = "Runge's function"
    stable_id = "as6jrx4s"
    param_names = ("r", "d1", "b")
    param_conditions = (RungesFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, b: float) -> float:
        """Evaluate ``F(u) - F(r)`` at ``u = x - c`` as 1 fraction, ``-25*offset*(u + r)/((1 + 25*r^2)*(1 + 25*u^2))``.

        ``offset`` is the offset of ``x`` from the root. The fraction has ``offset`` as a factor, so the fraction keeps
        its precision next to the root, where the difference of the 2 values would lose digits to cancellation.
        `cauchy_density_difference` computes the fraction, because ``F(u)`` is ``1/(1 + y^2)`` at ``y = 5*u``.
        """
        return cauchy_density_difference(5.0 * offset_from_root(x, c, r), 5.0 * r)

    def interval_bounds(self, r: float, d1: float, b: float) -> tuple[float, float]:
        """Return the interval ``[-d1*r, b]``."""
        return (-d1 * r, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: a root next to the crest, a root on the flank, and a root on the tail.

        - Next to the crest: ``r`` from 2^-20 to 2^-4 and ``b`` from 1 to 2^20. A wider interval gives easier test
          problems here.
        - On the flank: ``r`` from 0.05 to 1 and ``b`` from 2^7 to 2^40.
        - On the tail: ``r`` from 2 to 2^10 and ``b`` from 2^12 to 2^40.

        Every recipe has ``d1`` from -1 to 1. `check_param_tuple_validity` drops the tuples at both ends, where the
        lower bound lies on a root.
        """
        d1_axis = ParamAxis("d1", -1.0, 1.0, 0.1)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", -20.0, -4.0, 0.5, ParamNotation.POW2),
                    d1_axis,
                    ParamAxis("b", 0.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary=(
                    "The root lies close to the crest, where the function is nearly flat. The closer it lies, the "
                    "harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.05, 1.0, 0.05),
                    d1_axis,
                    ParamAxis("b", 7.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The root lies on the flank, and the rest of the interval is a long, nearly flat tail. The wider "
                    "the interval, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 1.0, 10.0, 0.25, ParamNotation.POW2),
                    d1_axis,
                    ParamAxis("b", 12.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The root lies far out on the tail, and the interval reaches up to extremely far beyond it. The "
                    "wider the interval, the harder the test problems. A root still further out is easier to find."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = RungesFunctionParamConditions
        if not 0.0 < r < b:
            return ParamTupleValidity.new_invalid(conditions.ROOT_LIES_BETWEEN_CREST_AND_UPPER_BOUND)
        elif not r >= _LOWEST_R:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_CREST)
        elif not -1.0 < d1 < 1.0:
            return ParamTupleValidity.new_invalid(conditions.LOWER_BOUND_LIES_BETWEEN_BOTH_ROOTS)
        else:
            return ParamTupleValidity.new_valid()

    # F is 1 at 0, 1/2 at 1/5 and -1/5, 1/5 at 2/5, and 1/26 at 1
    test_cases = (
        FormulaTestCase.value(params={"r": 0.2, "d1": 0.5, "b": 8.0}, x=0.2, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": 0.2, "d1": 0.5, "b": 8.0}, x=0.0, c=0.0, expected=0.5),  # the crest
        FormulaTestCase.value(params={"r": 0.2, "d1": 0.5, "b": 8.0}, x=0.4, c=0.0, expected=-0.3),
        FormulaTestCase.value(params={"r": 0.2, "d1": 0.5, "b": 8.0}, x=1.0, c=0.0, expected=1.0 / 26.0 - 0.5),
        FormulaTestCase.value(params={"r": 0.2, "d1": 0.5, "b": 8.0}, x=-0.2, c=0.0, expected=0.0),  # the 2nd root
        FormulaTestCase.value(params={"r": 0.2, "d1": 0.5, "b": 8.0}, x=0.5, c=0.5, expected=0.5),  # c shifts the crest
        FormulaTestCase.invalid(params={"r": 0.0, "d1": 0.5, "b": 8.0}),  # the root on the crest
        FormulaTestCase.invalid(params={"r": 2.0**-21, "d1": 0.5, "b": 8.0}),  # the root too close to the crest
        FormulaTestCase.invalid(params={"r": 0.2, "d1": 0.5, "b": 0.2}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"r": 0.2, "d1": -1.0, "b": 8.0}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"r": 0.2, "d1": 1.0, "b": 8.0}),  # the 2nd root on the lower bound
        FormulaTestCase.interval_bounds(params={"r": 0.25, "d1": 0.5, "b": 8.0}, expected=(-0.125, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RungesFunctionPresentation(FormulaPresentation, formula=RungesFunction):
    """This class declares what a reader sees of `RungesFunction`."""

    param_presentations = (
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=r"The location of the root at $\c = 0$, which is also its distance to the crest.",
        ),
        ParamPresentation(
            "d1",
            latex_symbol="d_1",
            meaning=(
                r"The distance from the crest to the lower bound at $\c = 0$, as a multiple of $\param{r}$. A negative "
                "value puts the lower bound right of the crest."
            ),
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\fn{F}(\x)", r"\frac{1}{1 + 25 \x^2}"),)
    expression = r"\fn{F}(\x - \c) - \fn{F}(\param{r})"
    interval = r"[-\param{d1} \param{r}, \param{b}]"
    summary = (
        "Runge's function, a bell with slowly falling flanks, minus its value at the root. The root lies right of the "
        "crest: next to it, on the flank, or far out on the tail."
    )
    notes = (
        r"$\fn{F}$ is the classical example of a function on which polynomial interpolation at evenly spaced values of "
        r"$\x$ fails. It has no root of its own, because it is always positive.",
        root_moves_by_c_note(r"\param{r}"),
        offset_from_root_note(r"\param{r}"),
        r"With $u = \param{r} + \Delta$, $f$ is computed as $$-\frac{25 \Delta (u + \param{r})}{(1 + 25 \param{r}^2) "
        r"(1 + 25 u^2)},$$ which loses no precision to cancellation next to the root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
