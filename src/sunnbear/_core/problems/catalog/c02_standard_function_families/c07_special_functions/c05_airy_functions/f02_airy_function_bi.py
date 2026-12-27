"""This formula is the Airy function Bi with its root at a zero, or Bi minus its value at the root."""

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    airy_bi_and_derivative,
    airy_bi_difference,
    airy_bi_of_sum,
    offset_from_root,
)

from .airy_function_zeros import AIRY_BI_ZEROS, airy_zero, is_only_zero_in_interval, is_valid_airy_zero_index
from .parameter_limits import HIGHEST_ROOT_OF_AI_AND_BI_FORMULAS, LOWEST_BOUND_OF_AI_AND_BI_FORMULAS

# `_VALUE_AT_LAST_MAXIMUM` is the value of Bi at its last maximum, at x = -4.0732, which mpmath computed. The maxima
# further left are lower.
_VALUE_AT_LAST_MAXIMUM = 0.39652283609446465


class AiryFunctionBi(Formula):
    """`AiryFunctionBi` is ``Bi(x - c) - Bi(r)``, or ``Bi(x - c)`` for a zero ``r``, on ``[r - d1, r + d2]``.

    ``Bi`` is a solution of ``y'' = x*y``. For ``x < 0`` it oscillates, with zeros that get closer together further
    left, and with a last maximum of 0.3965 at ``x = -4.0732``. For ``x > 0`` it grows faster than an exponential.

    - ``m`` picks the zero ``b_m`` of ``Bi``, counted from the right.
    - ``d`` is the root's offset from the zero, at ``c = 0``: ``r = b_m + d``. At ``d = 0`` the root is the zero, and
      otherwise a crossing of the level ``Bi(r)`` where ``Bi`` grows.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    A tuple is valid only when the interval lies above `LOWEST_BOUND_OF_AI_AND_BI_FORMULAS`, and holds 1 root at
    ``c = 0``:

    - at ``d = 0``, the interval lies between the zeros next to ``b_m``; for ``m = 1``, there is no zero right of it;
    - otherwise, ``m = 1``, the root is at most `HIGHEST_ROOT_OF_AI_AND_BI_FORMULAS`, and the level ``Bi(r)`` lies above
      the last maximum, so that no maximum on the left reaches the level.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``Bi(r + offset) - Bi(r)`` with `airy_bi_difference`, where ``offset = x - c - r``; next to the
    root, `airy_bi_difference` sums the Taylor series of ``Bi`` about ``r``, so that the difference does not cancel.

    At ``d = 0``, the formula computes ``Bi(r + offset)`` with `airy_bi_of_sum`, and subtracts nothing. ``Bi(r)`` would
    be 0 at the exact zero, but ``r`` is the zero rounded to a float64, so ``Bi(r)`` is about 1e-16. Subtracting it
    would add an error next to the root.

    References:
        - NIST Digital Library of Mathematical Functions, §9.2 for the definition, and §9.9 for the zeros.
          https://dlmf.nist.gov/9.2
    """

    number = (2, 7, 5, 2)
    name = "Airy function Bi"
    stable_id = "r5k1b3qr"
    param_names = ("m", "d", "d1", "d2")

    @staticmethod
    def parametrized_fun(x: float, c: float, m: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``Bi(r + offset)`` at ``d = 0``, else ``Bi(r + offset) - Bi(r)``, with ``offset = x - c - r``."""
        r = airy_zero(AIRY_BI_ZEROS, m) + d
        if d == 0.0:
            return airy_bi_of_sum(offset_from_root(x, c, r), r)
        else:
            return airy_bi_difference(x - c, offset_from_root(x, c, r), r)

    def interval_bounds(self, m: float, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``, with ``r = b_m + d``."""
        r = airy_zero(AIRY_BI_ZEROS, m) + d
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the first zeros, the first zero with a far upper bound, and level crossings.

        - The first 6 zeros: ``d = 0``, with both bounds at 0.3 or 0.9 from the root, so that the interval holds up to 1
          extremum on each side of the root.
        - The first zero and the growth: ``m = 1`` and ``d = 0``, with the lower bound up to 2 from the root, just right
          of the second zero, and the upper bound up to 64 from the root, where ``Bi`` is about 1e143.
        - Level crossings where ``Bi`` grows: ``m = 1``, with ``d`` from 1 to 9, so that the root lies between -0.17 and
          7.83. The lower bound lies up to 8 from the root, so that the interval can hold several oscillations, and the
          upper bound up to 32 from the root.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("m", 1.0, 6.0, 1.0),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.3, 0.9, 0.6),
                    ParamAxis("d2", 0.3, 0.9, 0.6),
                ),
                summary=(
                    "The root is one of the first zeros. Further left, the zeros look more and more like those of a "
                    "sine, so the recipe stops at the 6th."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("m", 1.0, 1.0, 1.0),
                    ParamAxis("d", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.4, 2.0, 0.4),
                    ParamAxis("d2", -2.0, 6.0, 0.5, ParamNotation.POW2),
                ),
                summary=(
                    "The root is the first zero. Test problems get harder as the interval reaches further into the "
                    "fast growth on the right."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m", 1.0, 1.0, 1.0),
                    ParamAxis("d", 1.0, 9.0, 0.5),
                    ParamAxis("d1", -1.0, 3.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", -2.0, 5.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=212,
                summary=(
                    "The root lies on the growth, with the lower bound up to far into the waves on the left. Test "
                    "problems get harder as the interval reaches further right."
                ),
            ),
        )

    def is_param_tuple_valid(self, m: float, d: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (is_valid_airy_zero_index(m) and d1 > 0.0 and d2 > 0.0):
            return False
        r = airy_zero(AIRY_BI_ZEROS, m) + d
        lower, upper = self.interval_bounds(m, d, d1, d2)
        if lower < LOWEST_BOUND_OF_AI_AND_BI_FORMULAS:
            return False
        elif d == 0.0:
            return is_only_zero_in_interval(AIRY_BI_ZEROS, m, lower, upper)
        elif m != 1.0 or r > HIGHEST_ROOT_OF_AI_AND_BI_FORMULAS:
            return False
        else:
            return airy_bi_and_derivative(r)[0] > _VALUE_AT_LAST_MAXIMUM

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(
            params={"m": 1.0, "d": 4.0, "d1": 1.0, "d2": 4.0}, x=AIRY_BI_ZEROS[0] + 4.0, c=0.0, expected=0.0
        ),
        # Bi(b_1 + 1)
        FormulaTestCase.value(
            params={"m": 1.0, "d": 0.0, "d1": 1.0, "d2": 4.0},
            x=AIRY_BI_ZEROS[0] + 1.0,
            c=0.0,
            expected=0.5365498768315733,
        ),
        # Bi(b_2 + 0.5)
        FormulaTestCase.value(
            params={"m": 2.0, "d": 0.0, "d1": 1.0, "d2": 1.0},
            x=AIRY_BI_ZEROS[1] + 0.5,
            c=0.0,
            expected=-0.33407597345746415,
        ),
        # Bi(b_1 + 3) - Bi(b_1 + 2)
        FormulaTestCase.value(
            params={"m": 1.0, "d": 2.0, "d1": 1.0, "d2": 4.0},
            x=AIRY_BI_ZEROS[0] + 3.0,
            c=0.0,
            expected=1.614083568539116,
        ),
        FormulaTestCase.invalid(params={"m": 0.0, "d": 0.0, "d1": 0.5, "d2": 0.5}),  # not an integer from 1 to 6
        FormulaTestCase.invalid(params={"m": 7.0, "d": 0.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m": 1.5, "d": 0.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m": 1.0, "d": 0.0, "d1": 0.0, "d2": 0.5}),  # the root on a bound
        FormulaTestCase.invalid(params={"m": 1.0, "d": 0.0, "d1": 0.5, "d2": 0.0}),
        FormulaTestCase.invalid(params={"m": 1.0, "d": 0.0, "d1": 2.5, "d2": 0.5}),  # the next zero inside
        FormulaTestCase.invalid(params={"m": 2.0, "d": 0.0, "d1": 0.5, "d2": 2.5}),
        FormulaTestCase.invalid(
            params={"m": 1.0, "d": 0.5, "d1": 0.25, "d2": 1.0}
        ),  # the last maximum lies above the level
        FormulaTestCase.invalid(params={"m": 2.0, "d": 4.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m": 1.0, "d": 10.0, "d1": 1.0, "d2": 1.0}),  # the root above 8
        FormulaTestCase.invalid(params={"m": 1.0, "d": 2.0, "d1": 13.0, "d2": 1.0}),  # the bound below -11.5
        FormulaTestCase.interval_bounds(
            params={"m": 2.0, "d": 0.0, "d1": 0.5, "d2": 1.0},
            expected=(AIRY_BI_ZEROS[1] - 0.5, AIRY_BI_ZEROS[1] + 1.0),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AiryFunctionBiPresentation(FormulaPresentation, formula=AiryFunctionBi):
    """This class declares what a reader sees of `AiryFunctionBi`."""

    param_presentations = (
        ParamPresentation(
            "m",
            latex_symbol="m",
            meaning=r"The index of the zero $b_{\param{m}}$ of $\operatorname{Bi}$, counted from the right.",
        ),
        ParamPresentation(
            "d", latex_symbol="d", meaning=r"The root's offset from the zero $b_{\param{m}}$, at $\c = 0$."
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = ((r"\tmp{r}", r"b_{\param{m}} + \param{d}"),)
    expression = (
        r"\begin{cases} \operatorname{Bi}(\x - \c) & \text{if } \param{d} = 0 \\ "
        r"\operatorname{Bi}(\x - \c) - \operatorname{Bi}(\tmp{r}) & \text{otherwise} \end{cases}"
    )
    interval = r"[b_{\param{m}} + \param{d} - \param{d1}, b_{\param{m}} + \param{d} + \param{d2}]"
    summary = (
        "The Airy function Bi, with 1 root: one of its first zeros, or a crossing of a level further right, where Bi "
        "grows faster than an exponential. Left of such a crossing, Bi oscillates below the level."
    )
    notes = (
        r"$\operatorname{Bi}$ is a solution of $y'' = \x y$. It oscillates for $\x < 0$, and its zeros are $b_1 = "
        r"-1.1737$, $b_2 = -3.2711$, $b_3 = -4.8307$ and so on, to the left. Its last maximum, 0.3965, lies at $\x = "
        r"-4.0732$.",
        root_moves_by_c_note(r"\tmp{r}"),
        offset_from_root_note(r"\tmp{r}"),
        r"Next to the root, the formula sums the Taylor series of $\operatorname{Bi}$ about $\tmp{r}$, so that it "
        r"keeps full precision there. At $\param{d} = 0$, it subtracts no level, because $\operatorname{Bi}(\tmp{r})$ "
        r"differs from 0 only through the rounding of the zero to a float.",
    )
    param_conditions = (
        r"$\param{m}$ is an integer from 1 to 6",
        r"$\param{d1} > 0$ and $\param{d2} > 0$",
        r"the interval lies above $-11.5$",
        r"for $\param{d} = 0$, the interval holds no other zero of $\operatorname{Bi}$",
        r"for $\param{d} \ne 0$, $\param{m} = 1$, the root is at most 8, and the level $\operatorname{Bi}(b_1 + "
        r"\param{d})$ lies above the last maximum of $\operatorname{Bi}$, so that the interval holds 1 root",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
