"""This formula is the derivative of the Airy function Bi, or that derivative minus its value at the root."""

from sunnbear._core.problems.catalog.presentation_notes import (
    c_range_too_narrow_reason,
    every_root_moves_by_c_note,
    offset_from_root_note,
)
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
    airy_bi_derivative_difference,
    airy_bi_zero,
    offset_from_root,
)

from .parameter_limits import (
    HIGHEST_X_WITH_SQUARABLE_VALUES,
    LOWEST_DISTANCE_OF_ROOT_FROM_EXTREMUM,
    AiryRootCountParamConditions,
    is_valid_n_roots,
)


class DerivativeOfTheAiryFunctionBiParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `DerivativeOfTheAiryFunctionBi`."""

    FUNCTION_IS_NEGATIVE_AT_LOWER_BOUND = (
        r"$\param{n}$ is odd, or $\param{n} = 0$ and $\param{r} > 0$, so that $f$ is negative at the lower bound"
    )
    R_IS_NOT_NEGATIVE_AND_FUNCTION_IS_POSITIVE_AT_UPPER_BOUND = (
        r"$0 \le \param{r} < \param{b}$, so that $f$ is positive at the upper bound"
    )
    AT_N_0_ROOT_IS_AWAY_FROM_TROUGH = (
        r"for $\param{n} = 0$, $\param{r} \ge 2^{-20}$, so that the root lies away from the trough where the interval "
        rf"starts, {c_range_too_narrow_reason()}"
    )
    FUNCTION_VALUES_ARE_SQUARABLE = (
        r"$\param{b} \le 64$, because some solvers square the function's values, which are about $3 \cdot 10^{148}$ at "
        r"64, and further right these squares would soon overflow"
    )


class DerivativeOfTheAiryFunctionBi(Formula):
    """`DerivativeOfTheAiryFunctionBi` is ``Bi'(x - c) - Bi'(r)``, or ``Bi'(x - c)`` for ``r = 0``, on ``[xi_n, b]``.

    For ``x < 0``, ``Bi'`` has waves that get slowly higher and closer together to the left, with its first root at
    ``x = -2.2944``. Its rightmost trough is 0.4483, at ``x = 0``, and right of it, ``Bi'`` grows faster than an
    exponential.

    - ``n`` is the number of roots of ``Bi'`` in the interval:

      - for ``n > 0``, the lower bound ``xi_n`` is the crest or trough just left of the ``n``-th root, counted from the
        right. ``xi_n`` is the ``(n + 1)``-th zero of ``Bi``, because ``Bi'' = x*Bi``, and the first zero of ``Bi`` lies
        right of all roots of ``Bi'``;
      - for ``n = 0``, the lower bound is ``xi_0 = 0``.
    - ``r`` is the location of the rightmost root at ``c = 0``, which sets the level ``Bi'(r)``. For ``r = 0``, the
      formula subtracts no level. For ``n = 0``, ``r`` is at least 2^-20.
    - ``b`` is the upper bound.

    A tuple is valid only when the function has opposite signs at both bounds. For ``r < b``, the function is positive
    at the upper bound. It is negative at the lower bound in 2 cases:

    - ``n`` is odd: the lower bound is a trough where ``Bi'`` is below 0;
    - ``n = 0`` and ``r > 0``: the lower bound is the trough at 0, where ``Bi'`` is below the level.

    ``b`` is at most `HIGHEST_X_WITH_SQUARABLE_VALUES`. Some solvers square the function's values, and further right
    these values are so large that the squares would overflow.

    ``c`` shifts x, so every root moves by ``c``.

    For ``r > 0``, the formula computes the difference with `airy_bi_derivative_difference`. Next to ``r``, that
    function sums the Taylor series of ``Bi'`` about ``r``, so that the difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §9.2 for the definition of ``Bi``, and §9.9 for the zeros of
          ``Bi`` and ``Bi'``. https://dlmf.nist.gov/9.2
    """

    number = (2, 7, 5, 4)
    name = "Derivative of the Airy function Bi"
    stable_id = "tpsqp0rp"
    param_names = ("n", "r", "b")
    param_conditions = (AiryRootCountParamConditions, DerivativeOfTheAiryFunctionBiParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, b: float) -> float:
        """Evaluate ``Bi'(x - c)`` for ``r = 0``, else ``Bi'(x - c) - Bi'(r)``."""
        if r == 0.0:
            return airy_bi_and_derivative(x - c)[1]
        else:
            return airy_bi_derivative_difference(x - c, offset_from_root(x, c, r), r)

    def interval_bounds(self, n: float, r: float, b: float) -> tuple[float, float]:
        """Return the interval ``[xi_n, b]``."""
        if n == 0.0:
            return (0.0, b)
        else:
            return (airy_bi_zero(n + 1.0), b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: the first root, many roots, and a level at the trough, on the growth, and across the waves.

        - The first root: ``n = 1`` and ``r = 0``, with ``b`` from 1/4 to 64.
        - Many roots: ``r = 0``, with ``n`` from 1 to 2^30 and the same ``b``.
        - A level next to the trough: ``n = 0``, with ``r`` from 2^-20 to 1/2, and ``b`` from 1 to 64.
        - A level on the growth: ``n = 0``, with ``r`` from 1 to 64, and ``b`` from 2 to 64.
        - A level across the waves and the growth: ``n`` from 1 to 2^30 and ``r`` from 1/4 to 16, with ``b`` from 4 to
          64.
        """
        no_level_axis = ParamAxis("r", 0.0, 0.0, 1.0)
        no_waves_axis = ParamAxis("n", 0.0, 0.0, 1.0)
        b_up_to_64_axis = ParamAxis("b", -2.0, 6.0, 0.25, ParamNotation.POW2)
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
                n_tuples=90,
                summary=(
                    "The interval holds many roots, on waves that get closer together to the left. More roots are "
                    "harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    no_waves_axis,
                    ParamAxis("r", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 6.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=70,
                summary=(
                    "The level lies just above a trough, so the root lies next to a smooth minimum, and the function "
                    "then grows faster than any exponential."
                ),
            ),
            ParamSubsetGrid(
                axes=(no_waves_axis, ParamAxis("r", 1.0, 64.0, 1.0), ParamAxis("b", 2.0, 64.0, 2.0)),
                n_tuples=160,
                summary=(
                    "The root lies on the growth, up to where the function is extremely large. The further up, the "
                    "harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("r", 0.25, 16.0, 0.25),
                    ParamAxis("b", 2.0, 6.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=140,
                summary=(
                    "The level lies on the growth, and the interval also holds from a few to very many waves on the "
                    "left. They get higher to the left, so some of them may reach the level."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, r: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DerivativeOfTheAiryFunctionBiParamConditions
        if not is_valid_n_roots(n):
            return ParamTupleValidity.new_invalid(AiryRootCountParamConditions.N_IS_INTEGER_IN_RANGE)
        elif not (n % 2.0 == 1.0 or (n == 0.0 and r > 0.0)):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NEGATIVE_AT_LOWER_BOUND)
        elif not 0.0 <= r < b:
            return ParamTupleValidity.new_invalid(conditions.R_IS_NOT_NEGATIVE_AND_FUNCTION_IS_POSITIVE_AT_UPPER_BOUND)
        elif n == 0.0 and r < LOWEST_DISTANCE_OF_ROOT_FROM_EXTREMUM:
            return ParamTupleValidity.new_invalid(conditions.AT_N_0_ROOT_IS_AWAY_FROM_TROUGH)
        elif not b <= HIGHEST_X_WITH_SQUARABLE_VALUES:
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_VALUES_ARE_SQUARABLE)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "r": 0.0, "b": 4.0}, x=0.0, c=0.0, expected=0.4482883573538264),
        FormulaTestCase.value(params={"n": 1.0, "r": 0.0, "b": 4.0}, x=1.5, c=0.5, expected=0.9324359333927756),
        FormulaTestCase.value(params={"n": 0.0, "r": 2.0, "b": 4.0}, x=2.0, c=0.0, expected=0.0),
        # Bi'(3) - Bi'(2)
        FormulaTestCase.value(params={"n": 0.0, "r": 2.0, "b": 4.0}, x=2.5, c=-0.5, expected=18.82153291644928),
        # Bi'(1) - Bi'(2)
        FormulaTestCase.value(params={"n": 0.0, "r": 2.0, "b": 4.0}, x=1.0, c=0.0, expected=-3.1682461165401143),
        FormulaTestCase.invalid(params={"n": -1.0, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0**31 + 1.0, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "r": 0.0, "b": 4.0}),  # no root
        FormulaTestCase.invalid(params={"n": 2.0, "r": 0.0, "b": 4.0}),  # f is positive at both bounds
        FormulaTestCase.invalid(params={"n": 1.0, "r": 0.0, "b": 0.0}),  # the upper bound is not above 0
        FormulaTestCase.invalid(params={"n": 0.0, "r": -1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "r": 4.0, "b": 4.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"n": 0.0, "r": 2.0**-21, "b": 4.0}),  # the root is too close to the trough
        FormulaTestCase.invalid(params={"n": 0.0, "r": 4.0, "b": 65.0}),  # f is too large at the upper bound
        FormulaTestCase.interval_bounds(params={"n": 0.0, "r": 2.0, "b": 4.0}, expected=(0.0, 4.0)),
        FormulaTestCase.interval_bounds(params={"n": 3.0, "r": 0.0, "b": 4.0}, expected=(-6.169852128310251, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DerivativeOfTheAiryFunctionBiPresentation(FormulaPresentation, formula=DerivativeOfTheAiryFunctionBi):
    """This class declares what a reader sees of `DerivativeOfTheAiryFunctionBi`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of roots of $\operatorname{Bi'}$ in the interval. If $\param{n} = 0$, the interval starts "
                r"at the trough at $\x = 0$, where the function is 0.45."
            ),
        ),
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of the rightmost root at $\c = 0$, which sets the level. If $\param{r} = 0$, there is "
                r"no level, and the roots are those of $\operatorname{Bi'}$."
            ),
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = (
        r"\begin{cases} \operatorname{Bi'}(\x - \c) & \text{if } \param{r} = 0 \\ "
        r"\operatorname{Bi'}(\x - \c) - \operatorname{Bi'}(\param{r}) & \text{otherwise} \end{cases}"
    )
    interval = r"[\xi_{\param{n}}, \param{b}]"
    summary = (
        "The derivative of the Airy function Bi, with or without a level. To the left, its waves get slowly higher, "
        "and lie closer and closer together. To the right, it grows faster than any exponential. The interval holds "
        "from 1 to very many roots."
    )
    notes = (
        r"$\operatorname{Bi}$ is a solution of $y'' = \x y$, so $\operatorname{Bi'}$ has a crest or a trough at every "
        r"zero of $\operatorname{Bi}$ and at 0. The rightmost trough, at 0, is 0.4483 high, so $\operatorname{Bi'}$ "
        r"has no root next to it.",
        r"$\xi_{\param{n}}$ is the crest or trough just left of the $\param{n}$-th root of $\operatorname{Bi'}$, "
        r"counted from the right: $\xi_1 = -3.2711$, $\xi_2 = -4.8307$, $\xi_3 = -6.1699$ and so on. $\xi_0 = 0$ is "
        r"the rightmost trough.",
        every_root_moves_by_c_note(),
        offset_from_root_note(r"\param{r}", root_name="the rightmost root"),
        r"For $\param{r} > 0$, the formula sums the Taylor series of $\operatorname{Bi'}$ about $\param{r}$ next to "
        r"the rightmost root, so that it keeps full precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
