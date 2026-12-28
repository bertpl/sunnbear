"""This formula is the Airy function Bi, or Bi minus its value at the root."""

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note, offset_from_root_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    airy_bi_and_derivative,
    airy_bi_derivative_zero,
    airy_bi_difference,
    offset_from_root,
)

from .parameter_limits import HIGHEST_X_WITH_SQUARABLE_VALUES, AiryRootCountParamConditions, is_valid_n_roots


class AiryFunctionBiParamConditions(ParamConditionsEnum):
    """`AiryFunctionBiParamConditions` holds the conditions on the parameters of `AiryFunctionBi`."""

    N_IS_NOT_0 = (
        r"$\param{n} \ge 1$, because an interval with 0 roots of $\operatorname{Bi}$ would have to start at a crest or "
        r"trough right of $\xi_1$, and $\operatorname{Bi}$ has none there"
    )
    AT_R_0_N_IS_ODD = r"for $\param{r} = 0$, $\param{n}$ is odd, so that $f$ is negative at the lower bound"
    R_IS_NOT_NEGATIVE_AND_FUNCTION_IS_POSITIVE_AT_UPPER_BOUND = (
        r"$0 \le \param{r} < \param{b}$, so that $f$ is positive at the upper bound"
    )
    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$\param{b} \le 64$, because some solvers square the function's values, which are about $3 \cdot 10^{147}$ at "
        r"64, and further right these squares would soon overflow"
    )


class AiryFunctionBi(Formula):
    """`AiryFunctionBi` is ``Bi(x - c) - Bi(r)``, or ``Bi(x - c)`` for ``r = 0``, on the interval ``[xi_n, b]``.

    ``Bi`` solves ``y'' = x*y``. For ``x < 0``, it has waves that get lower and closer together to the left, with its
    rightmost root at ``x = -1.1737``. Its last trough, the rightmost one, is at ``x = -2.2944``. Right of that
    trough, ``Bi`` grows, and for ``x > 0`` it grows faster than an exponential.

    - ``n`` is the number of roots of ``Bi`` in the interval. The lower bound ``xi_n`` is the crest or trough just left
      of the ``n``-th root, counted from the right: a trough for an odd ``n``, and a crest for an even ``n``. ``xi_n``
      is the ``n``-th zero of ``Bi'``.
    - ``r`` is the location of the root at ``c = 0``, which sets the level ``Bi(r)``. For ``r = 0``, the formula
      subtracts no level.
    - ``b`` is the upper bound.

    A tuple is valid only when the function has opposite signs at both bounds. For ``r < b``, the function is positive
    at the upper bound. It is negative at the lower bound in 2 cases:

    - ``n`` is odd: the lower bound is a trough where ``Bi`` is below 0;
    - ``r > 0``: the level is above ``Bi(0) = 0.6149``, and every crest is lower, at most 0.3965 high. The function
      with this level has 1 root, ``r``.

    ``b`` is at most `HIGHEST_X_WITH_SQUARABLE_VALUES`. Some solvers square the function's values, and further right
    these values are so large that the squares would overflow.

    ``c`` shifts x, so every root moves by ``c``.

    For ``r > 0``, the formula computes the difference with `airy_bi_difference`. Next to ``r``, that function sums the
    Taylor series of ``Bi`` about ``r``, so that the difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §9.2 for the definition, and §9.9 for the zeros of ``Bi`` and
          ``Bi'``. https://dlmf.nist.gov/9.2
    """

    number = (2, 7, 5, 2)
    name = "Airy function Bi"
    stable_id = "r5k1b3qr"
    param_names = ("n", "r", "b")
    param_conditions = (AiryRootCountParamConditions, AiryFunctionBiParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, b: float) -> float:
        """Evaluate ``Bi(x - c)`` for ``r = 0``, else ``Bi(x - c) - Bi(r)``."""
        if r == 0.0:
            return airy_bi_and_derivative(x - c)[0]
        else:
            return airy_bi_difference(x - c, offset_from_root(x, c, r), r)

    def interval_bounds(self, n: float, r: float, b: float) -> tuple[float, float]:
        """Return the interval ``[xi_n, b]``."""
        return (airy_bi_derivative_zero(n), b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: the first root, many roots, and a level on the growth, without and with waves below it.

        - The first root: ``n = 1`` and ``r = 0``, with ``b`` from 1/4 to 64.
        - Many roots: ``r = 0``, with ``n`` from 1 to 2^30 and the same ``b``.
        - A level on the growth: ``n = 1``, with ``r`` from 1 to 60, and ``b`` from 2 to 64.
        - A level on the growth, with waves below it: ``n`` from 2 to 2^20, with the same ``r`` and ``b``.
        """
        no_level_axis = ParamAxis("r", 0.0, 0.0, 1.0)
        b_up_to_64_axis = ParamAxis("b", -2.0, 6.0, 0.25, ParamNotation.POW2)
        r_on_growth_axis = ParamAxis("r", 1.0, 60.0, 1.0)
        b_on_growth_axis = ParamAxis("b", 2.0, 64.0, 2.0)
        return (
            ParamProductGrid(
                axes=(ParamAxis("n", 1.0, 1.0, 1.0), no_level_axis, b_up_to_64_axis),
                summary=(
                    "The interval holds only the first root. Test problems get harder as the interval reaches further "
                    "up the growth, which is faster than any exponential."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    no_level_axis,
                    b_up_to_64_axis,
                ),
                n_tuples=70,
                summary=(
                    "The interval holds many roots, on waves that get lower and closer together to the left, and may "
                    "reach far up the growth."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("n", 1.0, 1.0, 1.0), r_on_growth_axis, b_on_growth_axis),
                n_tuples=180,
                summary=(
                    "The root lies on the growth, up to where the function is extremely large, and the interval "
                    "starts at the last trough."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("n", 1.0, 20.0, 1.0, ParamNotation.POW2), r_on_growth_axis, b_on_growth_axis),
                n_tuples=180,
                summary=(
                    "The root lies on the growth, and the interval also holds from a few to extremely many waves, "
                    "which all stay below the level."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, r: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = AiryFunctionBiParamConditions
        if not is_valid_n_roots(n):
            return ParamTupleValidity.new_invalid(AiryRootCountParamConditions.N_IS_INTEGER_IN_RANGE)
        elif n == 0.0:
            return ParamTupleValidity.new_invalid(conditions.N_IS_NOT_0)
        elif not 0.0 <= r < b:
            return ParamTupleValidity.new_invalid(conditions.R_IS_NOT_NEGATIVE_AND_FUNCTION_IS_POSITIVE_AT_UPPER_BOUND)
        elif not b <= HIGHEST_X_WITH_SQUARABLE_VALUES:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        elif r == 0.0 and n % 2.0 == 0.0:
            return ParamTupleValidity.new_invalid(conditions.AT_R_0_N_IS_ODD)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "r": 0.0, "b": 4.0}, x=0.0, c=0.0, expected=0.6149266274460007),
        FormulaTestCase.value(params={"n": 1.0, "r": 0.0, "b": 4.0}, x=1.5, c=0.5, expected=1.2074235949528713),
        FormulaTestCase.value(params={"n": 1.0, "r": 2.0, "b": 4.0}, x=2.0, c=0.0, expected=0.0),
        # Bi(3) - Bi(2)
        FormulaTestCase.value(params={"n": 1.0, "r": 2.0, "b": 4.0}, x=2.5, c=-0.5, expected=10.739233963752017),
        # Bi(1) - Bi(2)
        FormulaTestCase.value(params={"n": 1.0, "r": 2.0, "b": 4.0}, x=1.0, c=0.0, expected=-2.0906714050253434),
        FormulaTestCase.invalid(params={"n": -1.0, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "r": 2.0, "b": 4.0}),  # no crest or trough for the lower bound
        FormulaTestCase.invalid(params={"n": 1.5, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0**31 + 1.0, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "r": 0.0, "b": 4.0}),  # f is positive at both bounds
        FormulaTestCase.invalid(params={"n": 1.0, "r": 0.0, "b": 0.0}),  # the upper bound is not above 0
        FormulaTestCase.invalid(params={"n": 1.0, "r": -1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "r": 4.0, "b": 4.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"n": 1.0, "r": 4.0, "b": 65.0}),  # f is too large at the upper bound
        FormulaTestCase.interval_bounds(params={"n": 1.0, "r": 0.0, "b": 4.0}, expected=(-2.294439682614123, 4.0)),
        FormulaTestCase.interval_bounds(params={"n": 2.0, "r": 2.0, "b": 4.0}, expected=(-4.073155089071828, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AiryFunctionBiPresentation(FormulaPresentation, formula=AiryFunctionBi):
    """This class declares what a reader sees of `AiryFunctionBi`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of roots of $\operatorname{Bi}$ in the interval. The interval starts at a trough for an "
                r"odd $\param{n}$, and at a crest for an even $\param{n}$."
            ),
        ),
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of the root at $\c = 0$, which sets the level. If $\param{r} = 0$, there is no level, "
                r"and the roots are those of $\operatorname{Bi}$."
            ),
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = (
        r"\begin{cases} \operatorname{Bi}(\x - \c) & \text{if } \param{r} = 0 \\ "
        r"\operatorname{Bi}(\x - \c) - \operatorname{Bi}(\param{r}) & \text{otherwise} \end{cases}"
    )
    interval = r"[\xi_{\param{n}}, \param{b}]"
    summary = (
        "The Airy function Bi, with or without a level. To the left, its waves get slowly lower, and lie closer and "
        "closer together. To the right, it grows faster than any exponential. The interval holds from 1 to very many "
        "roots."
    )
    notes = (
        r"$\operatorname{Bi}$ is a solution of $y'' = \x y$. Its roots are $-1.1737$, $-3.2711$, $-4.8307$ and so on, "
        r"to the left.",
        r"$\xi_{\param{n}}$ is the crest or trough just left of the $\param{n}$-th root of $\operatorname{Bi}$, "
        r"counted from the right: $\xi_1 = -2.2944$, $\xi_2 = -4.0732$, $\xi_3 = -5.5124$ and so on.",
        r"For $\param{r} > 0$, $f$ has 1 root. The level is then above $\operatorname{Bi}(0) = 0.6149$, and all waves "
        r"stay below it, because the highest crest, at $\xi_2$, is 0.3965 high.",
        every_root_moves_by_c_note(),
        offset_from_root_note(r"\param{r}"),
        r"For $\param{r} > 0$, the formula sums the Taylor series of $\operatorname{Bi}$ about $\param{r}$ next to the "
        r"root, so that it keeps full precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
