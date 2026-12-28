"""This formula is Wilkinson's second polynomial of degree ``n``, with ``c`` moving its zeros by a common factor."""

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ScalesX

from .helpers import DEGREE_1_NOTE, interval_by_parity_latex, is_valid_degree

# Above about degree 44 the values next to the lower bound of the interval underflow. The highest valid degree is a
# round degree below that, which leaves a margin for the values of ``c``.
HIGHEST_VALID_DEGREE = 40
HIGHEST_SWEPT_DEGREE = 20
# From this degree on, this formula's range of values exceeds the category's limit, `VALUE_RANGE_EXPONENT_LIMIT`.
FIRST_DEGREE_BEYOND_VALUE_RANGE_LIMIT = 11


class SecondWilkinsonPolynomialParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `SecondWilkinsonPolynomial`."""

    N_IS_INTEGER_IN_RANGE = r"$\param{n}$ is an integer from 2 to 40"


class SecondWilkinsonPolynomial(Formula):
    """`SecondWilkinsonPolynomial` is the product over ``k = 1..n`` of ``(x - 2^-(k + c))``.

    At ``c = 0`` its zeros are ``2^-1``, ``2^-2``, ..., ``2^-n``. Wilkinson's own second polynomial is the one of
    degree 20.

    ``n`` is the degree, an integer from 2 to `HIGHEST_VALID_DEGREE`. The function has ``n`` zeros in its interval for
    an odd ``n``, and ``n - 1`` for an even ``n``, whose interval leaves out the lowest zero.

    The zeros lie closer together toward the lower bound of the interval, each half as far from 0 as the one above
    it. The values of the function between the zeros get smaller toward that bound, so the range of values grows much
    faster with ``n`` than in `WilkinsonPolynomial`.

    ``c`` moves every zero by the same factor, ``2^-c``. In `WilkinsonPolynomial` the zeros are ``k + c``; here they
    are ``2^-(k + c)``.

    A shift of ``x`` does not work here: the lowest zeros lie about ``2^-n`` apart, so the calibrated range of ``c``
    would be so narrow that the values of ``c`` that a benchmark samples would hardly differ.

    References:
        - Wilkinson, J. H. (1959). The evaluation of the zeros of ill-conditioned polynomials. Part I. Numerische
          Mathematik 1, 150-166. https://doi.org/10.1007/BF01386381
        - Wilkinson, J. H. (1963). Rounding Errors in Algebraic Processes. Prentice-Hall.
    """

    number = (2, 1, 2, 10)
    name = "Second Wilkinson polynomial"
    stable_id = "q3zz7w4p"
    param_names = ("n",)
    param_conditions = (SecondWilkinsonPolynomialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the product over ``k = 1..n`` of ``(x - 2^-(k + c))``, 1 factor at a time."""
        zero_k = 2.0 ** (-c)
        value = 1.0
        for _ in range(int(n)):
            zero_k *= 0.5
            value *= x - zero_k
        return value

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return ``[2^-(n + 1), 1]`` for an odd ``n``, and ``[2^-(n - 0.5), 1]`` for an even ``n``.

        The bounds ``2^-(n + 1)`` and 1 lie a factor 2 beyond the outermost zeros. The bound ``2^-(n - 0.5)`` is the
        geometric mean of the 2 lowest zeros, ``2^-n`` and ``2^-(n - 1)``.
        """
        if int(n) % 2 == 1:
            return (2.0 ** -(n + 1.0), 1.0)
        else:
            return (2.0 ** -(n - 0.5), 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe that sweeps every degree from 1 to `HIGHEST_SWEPT_DEGREE`.

        The sweep ends at the degree of Wilkinson's own second polynomial, as an exception to the category's limit on
        the range of values, `VALUE_RANGE_EXPONENT_LIMIT`: this formula's range of values exceeds the limit from
        `FIRST_DEGREE_BEYOND_VALUE_RANGE_LIMIT` on, and a higher degree would widen the range further.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("n", 1.0, float(HIGHEST_SWEPT_DEGREE), 1.0),),
                summary=(
                    "From 1 root up to Wilkinson's own second polynomial, of degree 20. Test problems tend to get much "
                    "harder with more roots."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = SecondWilkinsonPolynomialParamConditions
        if not (is_valid_degree(n) and n <= HIGHEST_VALID_DEGREE):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # c = 1 halves the zeros, to 0.25 and 0.125
        FormulaTestCase.value(params={"n": 2.0}, x=1.0, c=1.0, expected=0.75 * 0.875),
        FormulaTestCase.value(params={"n": 2.0}, x=1.0, c=0.0, expected=0.375),  # (x - 0.5)*(x - 0.25)
        FormulaTestCase.value(params={"n": 2.0}, x=0.375, c=0.0, expected=-0.015625),  # between the 2 zeros
        FormulaTestCase.invalid(params={"n": 2.5}),  # degree that is not an integer
        FormulaTestCase.invalid(params={"n": 1.0}),  # degree 1, a straight line
        FormulaTestCase.invalid(params={"n": 41.0}),  # degree above the highest one
        FormulaTestCase.interval_bounds(params={"n": 2.0}, expected=(2.0**-1.5, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SecondWilkinsonPolynomialPresentation(FormulaPresentation, formula=SecondWilkinsonPolynomial):
    """This class declares what a reader sees of `SecondWilkinsonPolynomial`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    expression = r"\prod_{k=1}^{\param{n}} \left(\x - 2^{-(k + \c)}\right)"
    interval = interval_by_parity_latex(r"[2^{-(\param{n} + 1)}, 1]", r"[2^{-(\param{n} - 0.5)}, 1]")
    summary = (
        "Wilkinson's second polynomial, with roots that lie closer together toward the lower bound, each half as "
        "far from 0 as the one above it."
    )
    notes = (DEGREE_1_NOTE,)
    effect_of_c = ScalesX()
