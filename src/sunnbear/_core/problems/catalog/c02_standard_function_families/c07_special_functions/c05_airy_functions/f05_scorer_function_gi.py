"""This formula is the Scorer function Gi, or Gi minus its value at the root."""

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
    offset_from_root,
    scorer_gi_and_derivative,
    scorer_gi_difference,
    scorer_gi_extremum_left_of_maximum,
)

from .parameter_limits import LOWEST_DISTANCE_OF_ROOT_FROM_EXTREMUM, AiryRootCountParamConditions, is_valid_n_roots

# `_X_OF_MAXIMUM` is the location of the highest point of Gi, the rightmost zero of Gi', which mpmath computed.
_X_OF_MAXIMUM = 0.609075417073051


class ScorerFunctionGiParamConditions(ParamConditionsEnum):
    """`ScorerFunctionGiParamConditions` holds the conditions on the parameters of `ScorerFunctionGi`."""

    AT_LEVEL_0_BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"for $\param{d} = 0$, $\param{n}$ is odd and $\param{b} > 0$, so that $f$ has opposite signs at both bounds"
    )
    D_IS_NOT_NEGATIVE_AND_RIGHTMOST_ROOT_IS_INSIDE_INTERVAL = (
        r"$\param{d} \ge 0$; for $\param{d} > 0$, $\xi_0 + \param{d} < \param{b}$, so that the rightmost root lies "
        r"inside the interval"
    )
    AT_POSITIVE_LEVELS_ROOT_IS_AWAY_FROM_HIGHEST_POINT = (
        r"for $\param{d} > 0$, $\param{d} \ge 2^{-20}$, so that the rightmost root lies away from the highest point, "
        rf"{c_range_too_narrow_reason()}"
    )
    AT_POSITIVE_LEVELS_BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"for $\param{d} > 0$, $\fn{\mathrm{Gi}}$ is above the level at the lower bound, so that $f$ has opposite "
        r"signs at both bounds; $\param{n}$ is then even"
    )


class ScorerFunctionGi(Formula):
    """`ScorerFunctionGi` is ``Gi(x - c) - Gi(r)`` with ``r = xi_0 + d``, or ``Gi(x - c)`` for ``d = 0``.

    ``Gi`` solves ``y'' = x*y - 1/pi``. For ``x < 0``, it has waves that get lower and closer together to the left, with
    its first root at ``x = -0.7376``. Its highest point is 0.2458, at ``xi_0 = 0.6091``, and right of it, ``Gi`` falls
    slowly, like ``1/(pi*x)``.

    - ``n`` is the number of roots of ``Gi`` in the interval. For ``n > 0``, the lower bound ``xi_n`` is the crest or
      trough just left of the ``n``-th root, counted from the right. For ``n = 0``, the lower bound is ``xi_0``.
    - ``d`` is the distance from the highest point to the rightmost root at ``c = 0``. This distance sets the level
      ``Gi(r)``. For ``d = 0``, the formula subtracts no level. A nonzero ``d`` is at least 2^-20.
    - ``b`` is the upper bound.

    A tuple is valid only when the function has opposite signs at both bounds:

    - for ``d = 0``, ``n`` is odd, and ``b`` is above 0, right of every root: ``Gi`` is then negative at the lower bound
      and positive at the upper bound;
    - for ``d > 0``, ``r`` lies below ``b``, so that ``Gi`` is below the level at the upper bound. At the lower bound,
      ``Gi`` must be above the level, so ``n`` is even, and for ``n > 0``, the crest at ``xi_n`` lies above the level.

    ``c`` shifts x, so every root moves by ``c``.

    For ``d > 0``, the formula computes the difference with `scorer_gi_difference`. Next to ``r``, that function sums
    the Taylor series of ``Gi`` about ``r``; for a large ``r``, it subtracts 2 series in ``1/x`` term by term. In both
    cases, the difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §9.12 for the Scorer functions. https://dlmf.nist.gov/9.12
    """

    number = (2, 7, 5, 5)
    name = "Scorer function Gi"
    stable_id = "w2ugxvw0"
    param_names = ("n", "d", "b")
    param_conditions = (AiryRootCountParamConditions, ScorerFunctionGiParamConditions)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float, b: float) -> float:
        """Evaluate ``Gi(x - c)`` for ``d = 0``, else ``Gi(x - c) - Gi(r)`` with ``r = xi_0 + d``."""
        if d == 0.0:
            return scorer_gi_and_derivative(x - c)[0]
        else:
            r = _X_OF_MAXIMUM + d
            return scorer_gi_difference(x - c, offset_from_root(x, c, r), r)

    def interval_bounds(self, n: float, d: float, b: float) -> tuple[float, float]:
        """Return the interval ``[xi_n, b]``."""
        if n == 0.0:
            return (_X_OF_MAXIMUM, b)
        else:
            return (scorer_gi_extremum_left_of_maximum(n), b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: the first root, many roots, and a level at the maximum, on the tail, and across the waves.

        - The first root: ``n = 1`` and ``d = 0``, with ``b`` from 1 to 2^40.
        - Many roots: ``d = 0``, with ``n`` from 1 to 2^30 and the same range of ``b``.
        - A level next to the highest point: ``n = 0``, with ``d`` from 2^-20 to 1/2, and ``b`` from 2 to 2^20,
          because an even larger ``b`` mostly gives easier test problems.
        - A level on the tail: ``n = 0``, with ``d`` from 1/2 to 2^30, and ``b`` from 16 to 2^40.
        - A level across the waves and the tail: ``n`` from 2 to 2^30 and ``d`` from 1/4 to 2^20, with ``b`` from 32 to
          2^40.

        In the recipes with a level on the tail, and across the waves and the tail, ``d`` goes no higher, because the
        test problems get easier from about 2^20 on: the distance from the lower bound to the root is then a larger
        fraction of the interval's width.
        """
        no_level_axis = ParamAxis("d", 0.0, 0.0, 1.0)
        no_waves_axis = ParamAxis("n", 0.0, 0.0, 1.0)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 1.0, 1.0),
                    no_level_axis,
                    ParamAxis("b", 0.0, 40.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    "The interval holds only the first root. Test problems get harder as the interval reaches further "
                    "into the tail, which falls as slowly as 1/x."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    no_level_axis,
                    ParamAxis("b", 0.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The interval holds many roots, on waves that get lower and closer together to the left, and may "
                    "reach far into the slow tail."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    no_waves_axis,
                    ParamAxis("d", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 1.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=60,
                summary=(
                    "The level lies just below the highest point, so the root lies next to a smooth maximum. A "
                    "closer root is mostly harder to find. Even wider intervals would mostly be easier."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    no_waves_axis,
                    ParamAxis("d", -1.0, 30.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 4.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=120,
                summary=(
                    "The root lies on the tail, which falls as slowly as 1/x. Wider intervals are harder, but a root "
                    "extremely far out is easier to find."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -2.0, 20.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 5.0, 40.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=130,
                summary=(
                    "Both the waves and the tail cross the level, and the lower the level, the more waves cross it. "
                    "Wider intervals are mostly harder, but a root extremely far out on the tail is easier to find."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, d: float, b: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = ScorerFunctionGiParamConditions
        if not is_valid_n_roots(n):
            return ParamTupleValidity.new_invalid(AiryRootCountParamConditions.N_IS_INTEGER_IN_RANGE)

        if d == 0.0:
            if n % 2.0 == 1.0 and b > 0.0:
                return ParamTupleValidity.new_valid()
            else:
                return ParamTupleValidity.new_invalid(conditions.AT_LEVEL_0_BOUNDS_HAVE_OPPOSITE_SIGNS)
        elif not (d > 0.0 and _X_OF_MAXIMUM + d < b):
            return ParamTupleValidity.new_invalid(conditions.D_IS_NOT_NEGATIVE_AND_RIGHTMOST_ROOT_IS_INSIDE_INTERVAL)
        elif d < LOWEST_DISTANCE_OF_ROOT_FROM_EXTREMUM:
            return ParamTupleValidity.new_invalid(conditions.AT_POSITIVE_LEVELS_ROOT_IS_AWAY_FROM_HIGHEST_POINT)
        elif not self._has_opposite_signs_at_bounds(n, d, b):
            return ParamTupleValidity.new_invalid(conditions.AT_POSITIVE_LEVELS_BOUNDS_HAVE_OPPOSITE_SIGNS)
        else:
            return ParamTupleValidity.new_valid()

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "d": 0.0, "b": 4.0}, x=0.0, c=0.0, expected=0.20497554248200026),
        FormulaTestCase.value(params={"n": 1.0, "d": 0.0, "b": 4.0}, x=2.5, c=0.5, expected=0.16895356565401037),
        FormulaTestCase.value(params={"n": 0.0, "d": 1.0, "b": 4.0}, x=_X_OF_MAXIMUM + 1.0, c=0.0, expected=0.0),
        # Gi(xi_0 + 2) - Gi(xi_0 + 1)
        FormulaTestCase.value(
            params={"n": 0.0, "d": 1.0, "b": 4.0}, x=_X_OF_MAXIMUM + 2.0, c=0.0, expected=-0.06383558589913621
        ),
        FormulaTestCase.invalid(params={"n": -1.0, "d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0**31 + 1.0, "d": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "d": 0.0, "b": 4.0}),  # f is positive at both bounds
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.0, "b": 0.0}),  # the upper bound is not above 0
        FormulaTestCase.invalid(params={"n": 0.0, "d": -1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "d": 4.0, "b": 4.0}),  # the root right of the upper bound
        FormulaTestCase.invalid(params={"n": 0.0, "d": 2.0**-21, "b": 4.0}),  # too close to the highest point
        FormulaTestCase.invalid(params={"n": 1.0, "d": 1.0, "b": 4.0}),  # f is negative at both bounds
        FormulaTestCase.invalid(params={"n": 1024.0, "d": 1.0, "b": 4.0}),  # the crest lies below the level
        FormulaTestCase.interval_bounds(params={"n": 0.0, "d": 1.0, "b": 4.0}, expected=(_X_OF_MAXIMUM, 4.0)),
        FormulaTestCase.interval_bounds(params={"n": 1.0, "d": 0.0, "b": 4.0}, expected=(-2.2499542186388175, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ScorerFunctionGiPresentation(FormulaPresentation, formula=ScorerFunctionGi):
    """This class declares what a reader sees of `ScorerFunctionGi`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of roots of $\fn{\mathrm{Gi}}$ in the interval. If $\param{n} = 0$, the interval starts "
                r"at the highest point of the function."
            ),
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The distance of the rightmost root to the highest point, at $\c = 0$, which sets the level. If "
                r"$\param{d} = 0$, there is no level, and the roots are those of $\fn{\mathrm{Gi}}$."
            ),
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    definitions = (
        (
            r"\fn{\mathrm{Gi}}(\x)",
            r"\frac{1}{\pi} \int_0^{\infty} \sin\left(\frac{t^3}{3} + \x t\right) \, dt",
        ),
        (r"\tmp{r}", r"\xi_0 + \param{d}"),
    )
    expression = (
        r"\begin{cases} \fn{\mathrm{Gi}}(\x - \c) & \text{if } \param{d} = 0 \\ "
        r"\fn{\mathrm{Gi}}(\x - \c) - \fn{\mathrm{Gi}}(\tmp{r}) & \text{otherwise} \end{cases}"
    )
    interval = r"[\xi_{\param{n}}, \param{b}]"
    summary = (
        "The Scorer function Gi, with or without a level. To the left, its waves get ever lower, and lie closer and "
        "closer together. To the right, it falls as slowly as 1/x. The interval holds from 1 to very many roots."
    )
    notes = (
        r"$\fn{\mathrm{Gi}}$ is a solution of $y'' = \x y - \frac{1}{\pi}$.",
        r"$\xi_{\param{n}}$ is the crest or trough just left of the $\param{n}$-th root of $\fn{\mathrm{Gi}}$, "
        r"counted from the right: $\xi_1 = -2.2500$, $\xi_2 = -4.0840$, $\xi_3 = -5.5074$ and so on. $\xi_0 = 0.6091$ "
        r"is the highest point, where $\fn{\mathrm{Gi}}$ is 0.2458.",
        every_root_moves_by_c_note(),
        offset_from_root_note(r"\tmp{r}", root_name="the rightmost root"),
        r"For $\param{d} > 0$, the formula computes the difference next to the rightmost root as a series in "
        r"$\Delta$. For a large $\tmp{r}$, it subtracts 2 series in $\frac{1}{\x}$ term by term instead. Both ways "
        r"keep full precision there.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
