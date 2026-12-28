"""This formula is the logistic sigmoid minus its value at the root, ``sigma(x - c) - sigma(r)``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    HIGHEST_N_DECADES_OF_FUNCTION_VALUES,
    logistic_cdf_difference,
    offset_from_root,
)


class LogisticSigmoidParamConditions(ParamConditionsEnum):
    """`LogisticSigmoidParamConditions` holds the conditions on the parameters of `LogisticSigmoid`."""

    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$\param{r} \ge -300$, because some solvers square the function's values: at $\param{r} = -300$, $f$ is about "
        r"$-10^{-130}$ far left of the root, and the square of that value does not underflow"
    )
    R_IS_NOT_POSITIVE = (
        r"$\param{r} \le 0$, because a positive $\param{r}$ would give the same curves, turned by 180 degrees"
    )
    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$, so that the root lies inside the interval"


class LogisticSigmoid(Formula):
    """`LogisticSigmoid` is ``sigma(x - c) - sigma(r)``, ``sigma(y) = 1/(1 + e^-y)``, on ``[r - d1, r + d2]``.

    The logistic sigmoid, also known as the logistic growth curve, rises from 0 to 1 and gets extremely flat on both
    sides. It has no root of its own, so the formula subtracts its value at the root.

    - ``r`` is the root at ``c = 0``. At ``r = 0``, the root lies at the center of the rise; the lower ``r`` is, the
      further out the root lies on the flat left tail.

      - ``r`` is at most 0, because a positive ``r`` would give the same curves, turned by 180 degrees.
      - ``r`` is at least -300, because some solvers square f: far left of a root on the tail, f is about ``-exp(r)``,
        and for a much lower ``r``, the square of that value would underflow to 0.

    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound, both above 0.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    References:
        - Rumelhart, D. E., Hinton, G. E. and Williams, R. J. (1986). Learning representations by back-propagating
          errors. Nature 323(6088), 533-536. https://doi.org/10.1038/323533a0
    """

    number = (2, 11, 8)
    name = "Logistic sigmoid"
    stable_id = "hub1pxo9"
    param_names = ("r", "d1", "d2")
    param_conditions = (LogisticSigmoidParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``sigma(x - c) - sigma(r)`` with `logistic_cdf_difference`, without cancellation at the root."""
        return logistic_cdf_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 1 with the root at the center of the rise, and 2 with the root on the left tail.

        - The center: ``r = 0``, with ``d1`` from 2^-2 to 2^10 and ``d2`` from 2^11 to 2^40.
        - The left tail, with the root close to the lower bound: ``r`` from -2 to -2^8, with ``d1`` from 2^-2 to 2^4 and
          ``d2`` from 2^10 to 2^40.
        - The left tail, with a wide interval left of the root: ``r`` from -2 to -2^8, with ``d1`` from 2^10 to 2^40 and
          ``d2`` from 2^-2 to 2^40.
        """
        left_tail_r_axis = ParamAxis("r", 1.0, 8.0, 0.25, ParamNotation.NEG_POW2)
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", -2.0, 10.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 11.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary=(
                    "The root lies at the center of the rise, closer to the lower bound than to the upper one, which "
                    "is up to extremely far away. Wider intervals are harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    left_tail_r_axis,
                    ParamAxis("d1", -2.0, 4.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 10.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The root lies on the left tail, close to the lower bound, and the rise lies far from the upper "
                    "bound."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    left_tail_r_axis,
                    ParamAxis("d1", 10.0, 40.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The root lies on the left tail, and the interval reaches far to the left of it. The further out "
                    "the root, the harder the test problems."
                ),
            ),
        )

    def check_param_tuple_validity(self, r: float, d1: float, d2: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogisticSigmoidParamConditions
        # The limit of ``r`` comes from `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`, as for a factor ``exp(g)`` of f with
        # ``g = r``: on the left tail, f is about ``exp(r)*(exp(x - c - r) - 1)``.
        if not r >= -HIGHEST_N_DECADES_OF_FUNCTION_VALUES:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        elif not r <= 0.0:
            return ParamTupleValidity.new_invalid(conditions.R_IS_NOT_POSITIVE)
        elif not (d1 > 0.0 and d2 > 0.0):
            return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=0.5, c=0.5, expected=0.0),  # the root
        FormulaTestCase.value(params={"r": -2.0, "d1": 1.0, "d2": 4.0}, x=-1.5, c=0.5, expected=0.0),
        # sigma(0) - sigma(-ln(2)) = 1/2 - 1/3
        FormulaTestCase.value(
            params={"r": -math.log(2.0), "d1": 1.0, "d2": 4.0}, x=0.5, c=0.5, expected=1.0 / 6.0, rtol=1e-14
        ),
        # sigma(ln(3)) - sigma(0) = 3/4 - 1/2
        FormulaTestCase.value(
            params={"r": 0.0, "d1": 1.0, "d2": 4.0}, x=math.log(3.0), c=0.0, expected=0.25, rtol=1e-14
        ),
        FormulaTestCase.value(params={"r": 0.0, "d1": 1.0, "d2": 1e6}, x=1e6, c=0.0, expected=0.5),  # far right
        # far left of a root on the tail, where f is -sigma(r), which rounds to -e^r
        FormulaTestCase.value(
            params={"r": -200.0, "d1": 1e6, "d2": 4.0}, x=-1e6, c=0.0, expected=-math.exp(-200.0), rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"r": 0.5, "d1": 1.0, "d2": 4.0}),
        FormulaTestCase.invalid(params={"r": -301.0, "d1": 1.0, "d2": 4.0}),
        FormulaTestCase.invalid(params={"r": -2.0, "d1": 0.0, "d2": 4.0}),  # the root on a bound
        FormulaTestCase.invalid(params={"r": -2.0, "d1": 1.0, "d2": 0.0}),
        FormulaTestCase.interval_bounds(params={"r": -2.0, "d1": 1.0, "d2": 4.0}, expected=(-3.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogisticSigmoidPresentation(FormulaPresentation, formula=LogisticSigmoid):
    """This class declares what a reader sees of `LogisticSigmoid`."""

    param_presentations = (
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of the root at $\c = 0$: 0 is the center of the rise, and the further below 0, the "
                "further out on the flat tail."
            ),
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    expression = r"\logistic{\x - \c} - \logistic{\param{r}}"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The logistic sigmoid, also known as the logistic growth curve, minus its value at the root. The sigmoid rises "
        "from 0 to 1 and is extremely flat on both sides, and the root lies at the center of the rise or left of it."
    )
    notes = (
        root_moves_by_c_note(r"\param{r}"),
        r"Far left of the root, $f$ levels off at $-\logistic{\param{r}}$, and far right of it at "
        r"$1 - \logistic{\param{r}}$. For a root far out on the tail, $\logistic{\param{r}}$ is about $e^{\param{r}}$, "
        r"so the values of $f$ on the 2 sides of the root differ by many orders of magnitude.",
        offset_from_root_note(r"\param{r}"),
        r"Where $|\Delta| \le 1$, $f$ is computed as the product $$\logistic{\param{r}} \logistic{-\param{r} - \Delta} "
        r"(e^{\Delta} - 1),$$ which keeps full precision next to the root.",
        r"Where $|\Delta| > 1$, $f$ is computed as the difference of $\logistic{\param{r} + \Delta}$ and "
        r"$\logistic{\param{r}}$. There, 1 of these 2 values is at least 1.46 times the other, so their difference "
        r"loses almost no precision.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
