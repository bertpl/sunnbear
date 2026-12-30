"""This formula is the Airy function Ai, or Ai minus its value at the root."""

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
    airy_ai_derivative_zero,
    airy_ai_difference,
    offset_from_root,
)

from .parameter_limits import (
    LOWEST_DISTANCE_OF_ROOT_FROM_EXTREMUM,
    AiryRootCountParamConditions,
    is_valid_n_roots,
)

# `_X_OF_MAXIMUM` is the location of the last crest of Ai, which is its highest point and the rightmost zero of Ai'.
# mpmath computed it. It is a constant because each evaluation of the formula with a level uses it, and
# `airy_ai_derivative_zero` would run Newton's method each time.
_X_OF_MAXIMUM = -1.018792971647471


class AiryFunctionAiParamConditions(ParamConditionsEnum):
    """`AiryFunctionAiParamConditions` holds the conditions on the parameters of `AiryFunctionAi`."""

    AT_LEVEL_0_BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"for $\param{d} = 0$, $\param{n}$ is odd and $\param{b} > \xi_0$, so that $f$ has opposite signs at both "
        r"bounds"
    )
    AT_LEVEL_0_FUNCTION_IS_NONZERO_ON_TAIL = (
        r"for $\param{d} = 0$, $\operatorname{Ai}(\param{b}) \ge 2^{-1000}$, so that $f$ does not underflow to 0 on "
        "the tail"
    )
    D_IS_NOT_NEGATIVE_AND_RIGHTMOST_ROOT_IS_INSIDE_INTERVAL = (
        r"$\param{d} \ge 0$; for $\param{d} > 0$, $\xi_0 + \param{d} < \param{b}$, so that the rightmost root lies "
        r"inside the interval"
    )
    AT_POSITIVE_LEVELS_ROOT_IS_AWAY_FROM_CREST = (
        r"for $\param{d} > 0$, $\param{d} \ge 2^{-20}$, so that the rightmost root lies away from the last crest, "
        rf"{c_range_too_narrow_reason()}"
    )
    AT_POSITIVE_LEVELS_BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"for $\param{d} > 0$, $\operatorname{Ai}$ is above the level at the lower bound, so that $f$ has opposite "
        r"signs at both bounds; $\param{n}$ is then even"
    )
    AT_POSITIVE_LEVELS_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT = (
        r"for $\param{d} > 0$, $\operatorname{Ai}(\tmp{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of "
        "the root"
    )


class AiryFunctionAi(Formula):
    """`AiryFunctionAi` is ``Ai(x - c) - Ai(r)`` with ``r = xi_0 + d``, or ``Ai(x - c)`` for ``d = 0``.

    ``Ai`` solves ``y'' = x*y``. For ``x < 0``, it has waves that get lower and closer together to the left, with its
    rightmost root at ``x = -2.3381``. Its last crest, the rightmost one, is 0.5357 high, at ``xi_0 = -1.0188``. Right
    of that crest, ``Ai`` falls to 0, and for ``x > 0`` it falls faster than an exponential.

    - ``n`` is the number of roots of ``Ai`` in the interval. For ``n > 0``, the lower bound ``xi_n`` is the crest or
      trough just left of the ``n``-th root, counted from the right. For ``n = 0``, the lower bound is ``xi_0``. Each
      ``xi_n`` is a zero of ``Ai'``.
    - ``d`` is the distance from the last crest to the rightmost root at ``c = 0``. This distance sets the level
      ``Ai(r)``. For ``d = 0``, the formula subtracts no level. A nonzero ``d`` is at least 2^-20.
    - ``b`` is the upper bound.

    A tuple is valid only when the function has opposite signs at both bounds:

    - for ``d = 0``, ``n`` is odd, and ``b`` lies right of the last crest, which itself lies right of every root: ``Ai``
      is then negative at the lower bound and positive at the upper bound;
    - for ``d > 0``, ``r`` lies below ``b``, so that ``Ai`` is below the level at the upper bound. At the lower bound,
      ``Ai`` must be above the level, so ``n`` is even, and for ``n > 0``, the crest at ``xi_n`` lies above the level.

    On the tail, the function also has to stay large enough that it does not underflow to 0: for ``d = 0``, ``Ai(b)`` is
    at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`.

    For ``d > 0``, the function approaches ``-Ai(r)`` on the right, so ``Ai(r)`` must be at least
    `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`, and ``b`` needs no limit.

    ``c`` shifts x, so every root moves by ``c``.

    For ``d > 0``, the formula computes the difference with `airy_ai_difference`. Next to ``r``, that function sums the
    Taylor series of ``Ai`` about ``r``, so that the difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §9.2 for the definition, and §9.9 for the zeros of ``Ai`` and
          ``Ai'``. https://dlmf.nist.gov/9.2
    """

    number = (2, 7, 5, 1)
    name = "Airy function Ai"
    stable_id = "ivvlqp9o"
    param_names = ("n", "d", "b")
    param_conditions = (AiryRootCountParamConditions, AiryFunctionAiParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float, b: float) -> float:
        """Evaluate ``Ai(x - c)`` for ``d = 0``, else ``Ai(x - c) - Ai(r)`` with ``r = xi_0 + d``."""
        if d == 0.0:
            return airy_ai_and_derivative(x - c)[0]
        else:
            r = _X_OF_MAXIMUM + d
            return airy_ai_difference(x - c, offset_from_root(x, c, r), r)

    def interval_bounds(self, n: float, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[xi_n, b]``."""
        return (airy_ai_derivative_zero(n + 1.0), b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: the first root, many roots, and a level at the crest, on the tail, and across the waves.

        - The first root: ``n = 1`` and ``d = 0``, with ``b`` from 1/4 to 64.
        - Many roots: ``d = 0``, with ``n`` from 1 to 2^30 and the same ``b``.
        - A level next to the last crest: ``n = 0``, with ``d`` from 2^-20 to 1/2, and ``b`` from 1 to 2^20,
          because an even larger ``b`` mostly gives easier test problems.
        - A level on the tail: ``n = 0``, with ``d`` from 1/2 to 64, and ``b`` from 16 to 2^40.
        - A level across the waves and the tail: ``n`` from 2 to 2^30 and ``d`` from 1/2 to 64, with ``b`` from 128 to
          2^40. At the smallest ``d``, the level lies above the crest at the lower bound, so these tuples are invalid.

        ``b`` and ``d`` stop at 64, because larger values hardly change the difficulty.
        """
        no_level_axis = ParamAxis("d", 0.0, 0.0, 1.0)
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
                n_tuples=70,
                summary=(
                    "The interval holds many roots, on waves that get lower and closer together to the left, and may "
                    "reach far into the extremely flat tail. Reaching even further hardly changes the difficulty."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    no_waves_axis,
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=55,
                summary=(
                    "The level lies just below the last crest, so the root lies next to a smooth maximum. Even "
                    "wider intervals would mostly be easier."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    no_waves_axis,
                    ParamAxis("d", -1.0, 6.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", 4.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=100,
                summary=(
                    "The root lies on the tail, which falls faster than an exponential. The further out, the harder "
                    "the test problems, until the difficulty levels off."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -1.0, 6.0, 0.25, ParamNotation.POW2),
                    ParamAxis("b", 7.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The level lies above 0, so both the waves and the tail cross it. The closer the level is to 0, "
                    "the harder the test problems, until the difficulty levels off."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = AiryFunctionAiParamConditions
        if not is_valid_n_roots(n):
            return ParamTupleValidity.new_invalid(AiryRootCountParamConditions.N_IS_INTEGER_IN_RANGE)

        if d == 0.0:
            if not (n % 2.0 == 1.0 and b > _X_OF_MAXIMUM):
                return ParamTupleValidity.new_invalid(conditions.AT_LEVEL_0_BOUNDS_HAVE_OPPOSITE_SIGNS)
            elif not airy_ai_and_derivative(b)[0] >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
                return ParamTupleValidity.new_invalid(conditions.AT_LEVEL_0_FUNCTION_IS_NONZERO_ON_TAIL)
            else:
                return ParamTupleValidity.new_valid()
        elif not (d > 0.0 and _X_OF_MAXIMUM + d < b):
            return ParamTupleValidity.new_invalid(conditions.D_IS_NOT_NEGATIVE_AND_RIGHTMOST_ROOT_IS_INSIDE_INTERVAL)
        elif not airy_ai_and_derivative(_X_OF_MAXIMUM + d)[0] >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS:
            return ParamTupleValidity.new_invalid(
                conditions.AT_POSITIVE_LEVELS_FUNCTION_IS_NONZERO_ON_BOTH_SIDES_OF_ROOT
            )
        elif d < LOWEST_DISTANCE_OF_ROOT_FROM_EXTREMUM:
            return ParamTupleValidity.new_invalid(conditions.AT_POSITIVE_LEVELS_ROOT_IS_AWAY_FROM_CREST)
        elif not self._has_opposite_signs_at_bounds(n, d, b):
            return ParamTupleValidity.new_invalid(conditions.AT_POSITIVE_LEVELS_BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "d": 0.0, "b": 4.0}, x=0.0, c=0.0, expected=0.3550280538878172),
        FormulaTestCase.value(params={"n": 1.0, "d": 0.0, "b": 4.0}, x=1.5, c=0.5, expected=0.13529241631288141),
        FormulaTestCase.value(params={"n": 0.0, "d": 2.0, "b": 4.0}, x=_X_OF_MAXIMUM + 2.0, c=0.0, expected=0.0),
        # Ai(xi_0 + 4) - Ai(xi_0 + 2)
        FormulaTestCase.value(
            params={"n": 0.0, "d": 2.0, "b": 4.0}, x=_X_OF_MAXIMUM + 4.0, c=0.0, expected=-0.1314886423318743
        ),
        # Ai(xi_0 + 1) - Ai(xi_0 + 2)
        FormulaTestCase.value(
            params={"n": 0.0, "d": 2.0, "b": 4.0}, x=_X_OF_MAXIMUM + 1.0, c=0.0, expected=0.22158445808412394
        ),
        FormulaTestCase.invalid(params={"n": -1.0, "d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0**31 + 1.0, "d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "d": 0.0, "b": 4.0}),  # f is positive at both bounds
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.0, "b": -1.5}),  # the upper bound is left of the last crest
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.0, "b": 104.0}),  # f is too small at the upper bound
        FormulaTestCase.invalid(params={"n": 0.0, "d": -1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "d": 6.0, "b": 4.0}),  # the root right of the upper bound
        FormulaTestCase.invalid(params={"n": 0.0, "d": 2.0**-21, "b": 4.0}),  # the root is too close to the last crest
        FormulaTestCase.invalid(params={"n": 0.0, "d": 105.0, "b": 128.0}),  # the level is too close to 0
        FormulaTestCase.invalid(params={"n": 1.0, "d": 2.0, "b": 4.0}),  # f is negative at both bounds
        FormulaTestCase.invalid(params={"n": 1024.0, "d": 2.0, "b": 4.0}),  # the crest lies below the level
        FormulaTestCase.interval_bounds(params={"n": 0.0, "d": 2.0, "b": 4.0}, expected=(_X_OF_MAXIMUM, 4.0)),
        FormulaTestCase.interval_bounds(params={"n": 1.0, "d": 0.0, "b": 4.0}, expected=(-3.2481975821798366, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AiryFunctionAiPresentation(FormulaPresentation, formula=AiryFunctionAi):
    """This class declares what a reader sees of `AiryFunctionAi`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of roots of $\operatorname{Ai}$ in the interval. If $\param{n} = 0$, the interval starts "
                r"at the last crest of the function."
            ),
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The distance of the rightmost root to the last crest, at $\c = 0$, which sets the level. If "
                r"$\param{d} = 0$, there is no level, and the roots are those of $\operatorname{Ai}$."
            ),
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = ((r"\tmp{r}", r"\xi_0 + \param{d}"),)
    expression = (
        r"\begin{cases} \operatorname{Ai}(\x - \c) & \text{if } \param{d} = 0 \\ "
        r"\operatorname{Ai}(\x - \c) - \operatorname{Ai}(\tmp{r}) & \text{otherwise} \end{cases}"
    )
    interval = r"[\xi_{\param{n}}, \param{b}]"
    summary = (
        "The Airy function Ai, with or without a level. It describes, for example, the light next to a rainbow. To the "
        "left, its waves get slowly lower, and lie closer and closer together. To the right of its last crest, it "
        "falls to 0 faster than an exponential. The interval holds from 1 to very many roots."
    )
    notes = (
        r"$\operatorname{Ai}$ is a solution of $y'' = \x y$. Its roots are $-2.3381$, $-4.0879$, $-5.5206$ and so on, "
        r"to the left.",
        r"$\xi_{\param{n}}$ is the crest or trough just left of the $\param{n}$-th root of $\operatorname{Ai}$, "
        r"counted from the right: $\xi_1 = -3.2482$, $\xi_2 = -4.8201$, $\xi_3 = -6.1633$ and so on. $\xi_0 = "
        r"-1.0188$ is the last crest, where $\operatorname{Ai}$ is 0.5357.",
        every_root_moves_by_c_note(),
        offset_from_root_note(r"\tmp{r}", root_name="the rightmost root"),
        r"For $\param{d} > 0$, the formula sums the Taylor series of $\operatorname{Ai}$ about $\tmp{r}$ next to the "
        r"rightmost root, so that it keeps full precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
