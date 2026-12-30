"""This formula is the derivative of the Airy function Ai, or that derivative minus its value at the root."""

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
    LOWEST_ABS_VALUE_AWAY_FROM_ROOTS,
    airy_ai_and_derivative,
    airy_ai_derivative_difference,
    airy_ai_zero,
    offset_from_root,
)

from .parameter_limits import (
    LOWEST_DISTANCE_OF_ROOT_FROM_EXTREMUM,
    AiryRootCountParamConditions,
    is_valid_n_roots,
)


class DerivativeOfTheAiryFunctionAiParamConditions(ParamConditionsEnum):
    """This enum holds the conditions on the parameters of `DerivativeOfTheAiryFunctionAi`."""

    AT_R_0_BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"for $\param{r} = 0$, $\param{n}$ is odd and $\param{b} > 0$, so that $f$ has opposite signs at both bounds"
    )
    AT_R_0_FUNCTION_IS_NONZERO_ON_TAIL = (
        r"for $\param{r} = 0$, $|\operatorname{Ai'}(\param{b})| \ge 2^{-1000}$, so that $f$ does not underflow to 0 on "
        "the tail"
    )
    AT_NONZERO_R_BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"for $\param{r} \ne 0$, $\param{n}$ is even and $0 < \param{r} < \param{b}$, so that $f$ has opposite signs "
        r"at both bounds"
    )
    AT_N_0_ROOT_IS_AWAY_FROM_LOWEST_POINT = (
        r"for $\param{n} = 0$, $\param{r} \ge 2^{-20}$, so that the root lies away from the lowest point, where the "
        rf"interval starts, {c_range_too_narrow_reason()}"
    )
    AT_NONZERO_R_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"for $\param{r} \ne 0$, $|\operatorname{Ai'}(\param{r})| \ge 2^{-1000}$, so that $f$ stays nonzero on both "
        "sides of the root"
    )


class DerivativeOfTheAiryFunctionAi(Formula):
    """`DerivativeOfTheAiryFunctionAi` is ``Ai'(x - c) - Ai'(r)``, or ``Ai'(x - c)`` for ``r = 0``, on ``[xi_n, b]``.

    For ``x < 0``, ``Ai'`` has waves that get slowly higher and closer together to the left, with its first root at
    ``x = -1.0188``. For ``x > 0``, ``Ai'`` approaches 0 from below, faster than a decaying exponential. Its lowest
    point right of the waves is -0.2588, at ``x = 0``.

    - ``n`` is the number of roots of ``Ai'`` in the interval:

      - for ``n > 0``, the lower bound ``xi_n`` is the crest or trough just left of the ``n``-th root, counted from the
        right. ``xi_n`` is the ``n``-th zero of ``Ai``, because ``Ai'' = x*Ai``;
      - for ``n = 0``, the lower bound is ``xi_0 = 0``.
    - ``r`` is the location of the rightmost root at ``c = 0``, which sets the level ``Ai'(r)``. For ``r = 0``, the
      formula subtracts no level. For ``n = 0``, ``r`` is at least 2^-20.
    - ``b`` is the upper bound.

    A tuple is valid only when the function has opposite signs at both bounds:

    - for ``r = 0``, ``n`` is odd, because ``Ai'`` is negative at the upper bound, and the lower bound must be a crest,
      where ``Ai'`` is positive;
    - for ``r > 0``, ``n`` is even, and ``r`` lies below ``b``: ``Ai'`` is then above the level at the upper bound, and
      below it at the lower bound, which is a trough or 0.

    On the tail, the function also has to stay large enough that it does not underflow to 0: for ``r = 0``,
    ``abs(Ai'(b))`` is at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`.

    For ``r > 0``, f approaches ``-Ai'(r)`` far to the right, so ``abs(Ai'(r))`` must be at least
    `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`, and ``b`` needs no limit.

    ``c`` shifts x, so every root moves by ``c``.

    For ``r > 0``, the formula computes the difference with `airy_ai_derivative_difference`. Next to ``r``, that
    function sums the Taylor series of ``Ai'`` about ``r``, so that the difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §9.2 for the definition of ``Ai``, and §9.9 for the zeros of
          ``Ai`` and ``Ai'``. https://dlmf.nist.gov/9.2
    """

    number = (2, 7, 5, 3)
    name = "Derivative of the Airy function Ai"
    stable_id = "cky24cbr"
    param_names = ("n", "r", "b")
    param_conditions = (AiryRootCountParamConditions, DerivativeOfTheAiryFunctionAiParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, b: float) -> float:
        """Evaluate ``Ai'(x - c)`` for ``r = 0``, else ``Ai'(x - c) - Ai'(r)``."""
        if r == 0.0:
            return airy_ai_and_derivative(x - c)[1]
        else:
            return airy_ai_derivative_difference(x - c, offset_from_root(x, c, r), r)

    def interval_bounds(self, n: float, r: float, b: float) -> tuple[float, float]:
        """Return the interval ``[xi_n, b]``."""
        if n == 0.0:
            return (0.0, b)
        else:
            return (airy_ai_zero(n), b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 1 root, many roots, and a level at the lowest point, on the tail, and across the waves.

        - The first root: ``n = 1`` and ``r = 0``, with ``b`` from 1/4 to 64.
        - Many roots: ``r = 0``, with ``n`` from 1 to 2^30 and the same ``b``.
        - A level next to the lowest point right of the waves: ``n = 0``, with ``r`` from 2^-20 to 1/2, and ``b`` from 1
          to 2^20, because an even larger ``b`` mostly gives easier test problems.
        - A level on the tail: ``n = 0``, with ``r`` from 1/2 to 64, and ``b`` from 16 to 2^40.
        - A level across the waves and the tail: ``n`` from 2 to 2^30 and ``r`` from 1/4 to 64, with ``b`` from 128 to
          2^40.

        ``b`` and ``r`` stop at 64, because larger values hardly change the difficulty.
        """
        no_level_axis = ParamAxis("r", 0.0, 0.0, 1.0)
        no_waves_axis = ParamAxis("n", 0.0, 0.0, 1.0)
        b_up_to_64_axis = ParamAxis("b", -2.0, 6.0, 0.25, ParamNotation.POW2)
        return (
            ParamProductGrid(
                axes=(ParamAxis("n", 1.0, 1.0, 1.0), no_level_axis, b_up_to_64_axis),
                summary=(
                    "The interval holds only the first root. Test problems get harder as the interval reaches further "
                    "into the extremely flat tail, until the difficulty levels off."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    no_level_axis,
                    b_up_to_64_axis,
                ),
                n_tuples=110,
                summary=(
                    "The interval holds many roots, on waves that get closer together to the left, and may reach far "
                    "into the extremely flat tail. Reaching even further hardly changes the difficulty."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    no_waves_axis,
                    ParamAxis("r", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=60,
                summary=(
                    "The level lies just above the lowest point right of the waves, so the root lies next to a smooth "
                    "minimum. A closer root is mostly harder to find. Even wider intervals would mostly be "
                    "easier."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    no_waves_axis,
                    ParamAxis("r", -1.0, 6.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", 4.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The root lies on the tail, which rises to 0 faster than an exponential. The further out, the "
                    "harder the test problems, until the difficulty levels off."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("r", -2.0, 6.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", 7.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "The level lies just below 0, so all waves cross it, and the tail crosses it once more. The "
                    "closer the level is to 0, the harder the test problems, until the difficulty levels off."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, r: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DerivativeOfTheAiryFunctionAiParamConditions
        if not is_valid_n_roots(n):
            return ParamTupleValidity.new_invalid(AiryRootCountParamConditions.N_IS_INTEGER_IN_RANGE)

        if r == 0.0:
            if not (n % 2.0 == 1.0 and b > 0.0):
                return ParamTupleValidity.new_invalid(conditions.AT_R_0_BOUNDS_HAVE_OPPOSITE_SIGNS)
            elif not abs(airy_ai_and_derivative(b)[1]) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
                return ParamTupleValidity.new_invalid(conditions.AT_R_0_FUNCTION_IS_NONZERO_ON_TAIL)
            else:
                return ParamTupleValidity.new_valid()
        elif not (n % 2.0 == 0.0 and 0.0 < r < b):
            return ParamTupleValidity.new_invalid(conditions.AT_NONZERO_R_BOUNDS_HAVE_OPPOSITE_SIGNS)
        elif n == 0.0 and r < LOWEST_DISTANCE_OF_ROOT_FROM_EXTREMUM:
            return ParamTupleValidity.new_invalid(conditions.AT_N_0_ROOT_IS_AWAY_FROM_LOWEST_POINT)
        elif not abs(airy_ai_and_derivative(r)[1]) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(conditions.AT_NONZERO_R_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "r": 0.0, "b": 4.0}, x=0.0, c=0.0, expected=-0.2588194037928068),
        FormulaTestCase.value(params={"n": 1.0, "r": 0.0, "b": 4.0}, x=1.5, c=0.5, expected=-0.1591474412967932),
        FormulaTestCase.value(params={"n": 0.0, "r": 2.0, "b": 4.0}, x=2.0, c=0.0, expected=0.0),
        # Ai'(3) - Ai'(2)
        FormulaTestCase.value(params={"n": 0.0, "r": 2.0, "b": 4.0}, x=2.5, c=-0.5, expected=0.041177407727702314),
        # Ai'(1) - Ai'(2)
        FormulaTestCase.value(params={"n": 0.0, "r": 2.0, "b": 4.0}, x=1.0, c=0.0, expected=-0.10605705686313958),
        FormulaTestCase.invalid(params={"n": -1.0, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0**31 + 1.0, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "r": 0.0, "b": 4.0}),  # f is negative at both bounds
        FormulaTestCase.invalid(params={"n": 1.0, "r": 0.0, "b": 0.0}),  # the upper bound is not above 0
        FormulaTestCase.invalid(params={"n": 1.0, "r": 0.0, "b": 104.0}),  # f is too small at the upper bound
        FormulaTestCase.invalid(params={"n": 1.0, "r": 2.0, "b": 4.0}),  # f is positive at both bounds
        FormulaTestCase.invalid(params={"n": 0.0, "r": -1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "r": 4.0, "b": 4.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"n": 0.0, "r": 2.0**-21, "b": 4.0}),  # the root is too close to 0
        FormulaTestCase.invalid(params={"n": 0.0, "r": 104.0, "b": 128.0}),  # the level is too close to 0
        FormulaTestCase.interval_bounds(params={"n": 0.0, "r": 2.0, "b": 4.0}, expected=(0.0, 4.0)),
        FormulaTestCase.interval_bounds(params={"n": 3.0, "r": 0.0, "b": 4.0}, expected=(-5.520559828095551, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DerivativeOfTheAiryFunctionAiPresentation(FormulaPresentation, formula=DerivativeOfTheAiryFunctionAi):
    """This class declares what a reader sees of `DerivativeOfTheAiryFunctionAi`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of roots of $\operatorname{Ai'}$ in the interval. If $\param{n} = 0$, the interval starts "
                r"at the function's lowest point right of its waves, at $\x = 0$."
            ),
        ),
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of the rightmost root at $\c = 0$, which sets the level. If $\param{r} = 0$, there is "
                r"no level, and the roots are those of $\operatorname{Ai'}$."
            ),
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = (
        r"\begin{cases} \operatorname{Ai'}(\x - \c) & \text{if } \param{r} = 0 \\ "
        r"\operatorname{Ai'}(\x - \c) - \operatorname{Ai'}(\param{r}) & \text{otherwise} \end{cases}"
    )
    interval = r"[\xi_{\param{n}}, \param{b}]"
    summary = (
        "The derivative of the Airy function Ai, with or without a level. To the left, its waves get slowly higher, "
        "and lie closer and closer together. To the right, it rises to 0 from below, faster than an exponential. The "
        "interval holds from 1 to very many roots."
    )
    notes = (
        r"$\operatorname{Ai}$ is a solution of $y'' = \x y$, so $\operatorname{Ai'}$ has a crest or a trough at every "
        r"zero of $\operatorname{Ai}$ and at 0.",
        r"$\xi_{\param{n}}$ is the crest or trough just left of the $\param{n}$-th root of $\operatorname{Ai'}$, "
        r"counted from the right: $\xi_1 = -2.3381$, $\xi_2 = -4.0879$, $\xi_3 = -5.5206$ and so on. $\xi_0 = 0$ is "
        r"the lowest point right of the waves.",
        every_root_moves_by_c_note(),
        offset_from_root_note(r"\param{r}", root_name="the rightmost root"),
        r"For $\param{r} > 0$, the formula sums the Taylor series of $\operatorname{Ai'}$ about $\param{r}$ next to "
        r"the rightmost root, so that it keeps full precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
