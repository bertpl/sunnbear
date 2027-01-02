"""This formula is a line plus the mean ``E_n(x)`` of ``n`` even powers from 2, ``x + w*(E_n(x) - 1) + c``."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamConditionsEnum, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import is_valid_term_count, term_count_axis, weight_recipes

# ``LOWEST_POWER`` is the lowest power of the sum.
LOWEST_POWER = 2


class LinearPlusSumOfEvenPowersParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `LinearPlusSumOfEvenPowers`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n}$ is an integer of at least 2"


class LinearPlusSumOfEvenPowers(Formula):
    """`LinearPlusSumOfEvenPowers` is the polynomial ``x + w*(E_n(x) - 1) + c`` with a sum of ``n`` even powers.

    ``E_n(x) = (x^2 + x^4 + ... + x^(2*n))/n`` is the mean of the first ``n`` even powers. Dividing by ``n`` makes the
    function pass through ``(-1, -1)`` and ``(1, 1)`` at ``c = 0``, for every ``n`` and ``w``.

    - ``n`` is the number of terms of the sum, at least 2: with 1 term the function equals the function of
      `LinearPlusEvenPower` at the power 2. More terms steepen the function toward the bounds. The term ``x^2`` keeps
      the function curved around 0 for every ``n``, whereas a single high power is nearly flat there.
    - ``w`` is the weight of the sum, as in `LinearPlusEvenPower`.
    """

    number = (2, 1, 1, 3)
    name = "Linear plus sum of even powers"
    stable_id = "ag0e1m4j"
    param_names = ("n", "w")
    param_conditions = (LinearPlusSumOfEvenPowersParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, w: float) -> float:
        """Evaluate ``x + w*(E_n(x) - 1) + c``."""
        n_terms = int(n)
        x_squared = x * x
        term = 1.0
        sum_of_powers = 0.0
        for _ in range(n_terms):
            term *= x_squared
            sum_of_powers += term
        return x + w * (sum_of_powers / n_terms - 1.0) + c

    def interval_bounds(self, n: float, w: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``, which every parameter tuple shares."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipes of `weight_recipes`, with the number of terms ``n`` as the first parameter."""
        return weight_recipes(term_count_axis(LOWEST_POWER), power_term_name="even powers", n_tuples_of_main_recipe=60)

    def check_param_tuple_validity(self, n: float, w: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LinearPlusSumOfEvenPowersParamConditions
        if not is_valid_term_count(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # E_2(0.5) = (0.25 + 0.0625)/2 = 0.15625
        FormulaTestCase.value(params={"n": 2.0, "w": 1.0}, x=0.5, c=0.0, expected=-0.34375),
        FormulaTestCase.value(params={"n": 2.0, "w": 1.0}, x=0.5, c=0.5, expected=0.15625),  # c shifts the value
        FormulaTestCase.value(params={"n": 3.0, "w": 2.0}, x=-1.0, c=0.0, expected=-1.0),  # through (-1, -1)
        FormulaTestCase.invalid(params={"n": 2.5, "w": 1.0}),  # number of terms that is not an integer
        FormulaTestCase.invalid(params={"n": 1.0, "w": 1.0}),  # a sum of 1 term
        FormulaTestCase.interval_bounds(params={"n": 2.0, "w": 1.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LinearPlusSumOfEvenPowersPresentation(FormulaPresentation, formula=LinearPlusSumOfEvenPowers):
    """This class declares what a reader sees of `LinearPlusSumOfEvenPowers`."""

    param_presentations = (
        ParamPresentation("n", latex_symbol="n"),
        ParamPresentation("w", latex_symbol="w"),
    )
    expression = r"\x + \param{w} \left(\frac{1}{\param{n}} \sum_{k=1}^{\param{n}} \x^{2k} - 1\right) + \c"
    interval = "[-1, 1]"
    summary = "A line bent by a sum of even powers, with 1 root."
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
