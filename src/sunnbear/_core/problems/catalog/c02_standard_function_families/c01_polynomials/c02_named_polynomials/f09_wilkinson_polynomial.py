"""This formula is Wilkinson's polynomial of degree ``n``, divided by ``n!``, with ``x`` shifted by ``c``."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamConditionsEnum, ParamRecipe, ParamTupleValidity
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY

from .helpers import DEGREE_1_NOTE, degree_sweep_within_value_range_limit, interval_by_parity_latex, is_valid_degree

# The sweep ends at the highest degree within the category's limit on the range of values, `VALUE_RANGE_EXPONENT_LIMIT`.
HIGHEST_SWEPT_DEGREE = 63


class WilkinsonPolynomialParamConditions(ParamConditionsEnum):
    """`WilkinsonPolynomialParamConditions` holds the conditions on the parameters of `WilkinsonPolynomial`."""

    N_IS_INTEGER_OF_AT_LEAST_2 = r"$\param{n}$ is an integer of at least 2"


class WilkinsonPolynomial(Formula):
    """`WilkinsonPolynomial` is the product over ``k = 1..n`` of ``(x - c - k)/k``.

    At ``c = 0`` its zeros are 1, 2, ..., ``n``. Wilkinson's own polynomial is the one of degree 20.

    ``n`` is the degree, an integer of at least 2. The function has ``n`` zeros in its interval for an odd ``n``, and
    ``n - 1`` for an even ``n``, whose interval leaves out the zero at 1.

    The amplitude is largest next to the bounds of the interval and smallest in its middle, and the ratio between
    the 2 grows quickly with ``n``.

    The function is a product, and `parametrized_fun` evaluates it as one. Wilkinson's polynomial is known for its
    expanded form, in which rounding errors make the computed values noisy near the zeros. The product has no such
    noise, and a function with noise belongs to another category.

    Each factor is divided by ``k``, which divides the polynomial by ``n!``: the function is then 1 at the upper
    bound for every ``n``. The division moves no zero, because it only scales the function.

    ``c`` shifts ``x`` by ``c`` itself, not by ``c/n^2`` as in the formulas whose polynomials are orthogonal on
    ``[-1, 1]``, because the zeros lie 1 apart for every ``n``.

    References:
        - Wilkinson, J. H. (1959). The evaluation of the zeros of ill-conditioned polynomials. Part I. Numerische
          Mathematik 1, 150-166. https://doi.org/10.1007/BF01386381
        - Wilkinson, J. H. (1963). Rounding Errors in Algebraic Processes. Prentice-Hall.
    """

    number = (2, 1, 2, 9)
    name = "Wilkinson polynomial"
    stable_id = "ss050pwj"
    param_names = ("n",)
    param_conditions = (WilkinsonPolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the product over ``k = 1..n`` of ``(x - c - k)/k``, 1 factor at a time."""
        u = x - c
        value = 1.0
        for k in range(1, int(n) + 1):
            value *= (u - k) / k
        return value

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return ``[0, n + 1]`` for an odd ``n``, and ``[1.5, n + 1]`` for an even ``n``.

        The bounds 0 and ``n + 1`` lie 1 beyond the outermost zeros, and the bound 1.5 lies midway between the 2
        lowest zeros.
        """
        if int(n) % 2 == 1:
            return (0.0, n + 1.0)
        else:
            return (1.5, n + 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps every degree from 1 to `HIGHEST_SWEPT_DEGREE`.

        A higher degree mainly widens the range of values between the middle of the interval and its bounds, and a
        wide range of values is not the purpose of this formula, so the sweep ends at the category's limit on the range
        of values, `VALUE_RANGE_EXPONENT_LIMIT`.
        """
        return (degree_sweep_within_value_range_limit(HIGHEST_SWEPT_DEGREE),)

    def check_param_tuple_validity(self, n: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = WilkinsonPolynomialParamConditions
        if not is_valid_degree(n):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_OF_AT_LEAST_2)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0}, x=1.5, c=0.0, expected=-0.125),  # (u - 1)*(u - 2)/2
        FormulaTestCase.value(params={"n": 2.0}, x=2.0, c=0.5, expected=-0.125),  # c shifts x to u = 1.5
        FormulaTestCase.value(params={"n": 3.0}, x=4.0, c=0.0, expected=1.0),  # 1 at the upper bound
        FormulaTestCase.value(params={"n": 3.0}, x=0.0, c=0.0, expected=-1.0),  # -1 at the lower bound of an odd n
        FormulaTestCase.invalid(params={"n": 2.5}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 1.0}),  # degree 1, a straight line
        FormulaTestCase.interval_bounds(params={"n": 3.0}, expected=(0.0, 4.0)),
        FormulaTestCase.interval_bounds(params={"n": 20.0}, expected=(1.5, 21.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class WilkinsonPolynomialPresentation(FormulaPresentation, formula=WilkinsonPolynomial):
    """This class declares what a reader sees of `WilkinsonPolynomial`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    expression = r"\prod_{k=1}^{\param{n}} \frac{\x - \c - k}{k}"
    interval = interval_by_parity_latex(r"[0, \param{n} + 1]", r"[1.5, \param{n} + 1]")
    summary = (
        r"Wilkinson's polynomial, with equally spaced roots and, for a large $\param{n}$, an amplitude far larger "
        r"next to the bounds than in the middle."
    )
    notes = (DEGREE_1_NOTE,)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
