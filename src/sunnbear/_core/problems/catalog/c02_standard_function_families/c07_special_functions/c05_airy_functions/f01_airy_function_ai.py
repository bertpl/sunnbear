"""This formula is the Airy function Ai with its root at a zero, or Ai minus its value at the root."""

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
    airy_ai_and_derivative,
    airy_ai_difference,
    airy_ai_of_sum,
    offset_from_root,
)

from .airy_function_zeros import AIRY_AI_ZEROS, airy_zero, is_only_zero_in_interval, is_valid_airy_zero_index
from .parameter_limits import HIGHEST_ROOT_OF_AI_AND_BI_FORMULAS, LOWEST_BOUND_OF_AI_AND_BI_FORMULAS

# `_X_OF_LAST_MAXIMUM` is the location of the last maximum of Ai, the first zero of Ai', which mpmath computed.
_X_OF_LAST_MAXIMUM = -1.018792971647471


class AiryFunctionAi(Formula):
    """`AiryFunctionAi` is ``Ai(x - c) - Ai(r)``, or ``Ai(x - c)`` for a zero ``r``, on ``[r - d1, r + d2]``.

    ``Ai`` is a solution of ``y'' = x*y``. For ``x < 0`` it oscillates, with zeros that get closer together further
    left. From its last maximum, 0.5357 at ``x = -1.0188``, it decays toward 0, for ``x > 0`` faster than an
    exponential.

    - ``m`` picks the zero ``a_m`` of ``Ai``, counted from the right.
    - ``d`` is the root's offset from the zero, at ``c = 0``: ``r = a_m + d``. At ``d = 0`` the root is the zero, and
      otherwise a crossing of the level ``Ai(r)`` where ``Ai`` decays.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    A tuple is valid only when the interval lies above `LOWEST_BOUND_OF_AI_AND_BI_FORMULAS`, and holds 1 root at
    ``c = 0``:

    - at ``d = 0``, the interval lies between the zeros next to ``a_m``; for ``m = 1``, there is no zero right of it;
    - otherwise, ``m = 1``, and the root lies right of the last maximum and is at most
      `HIGHEST_ROOT_OF_AI_AND_BI_FORMULAS`. ``Ai`` crosses the level also left of that maximum, and the lower bound lies
      between that crossing and the root.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``Ai(r + offset) - Ai(r)`` with `airy_ai_difference`, where ``offset = x - c - r``; next to the
    root, `airy_ai_difference` sums the Taylor series of ``Ai`` about ``r``, so that the difference does not cancel.

    At ``d = 0``, the formula computes ``Ai(r + offset)`` with `airy_ai_of_sum`, and subtracts nothing. ``Ai(r)`` would
    be 0 at the exact zero, but ``r`` is the zero rounded to a float64, so ``Ai(r)`` is about 1e-16. Subtracting it
    would add an error that is far larger than ``Ai`` on its tail.

    References:
        - NIST Digital Library of Mathematical Functions, §9.2 for the definition, and §9.9 for the zeros.
          https://dlmf.nist.gov/9.2
    """

    number = (2, 7, 5, 1)
    name = "Airy function Ai"
    stable_id = "ivvlqp9o"
    param_names = ("m", "d", "d1", "d2")

    @staticmethod
    def parametrized_fun(x: float, c: float, m: float, d: float, d1: float, d2: float) -> float:
        """Evaluate ``Ai(r + offset)`` at ``d = 0``, else ``Ai(r + offset) - Ai(r)``, with ``offset = x - c - r``."""
        r = airy_zero(AIRY_AI_ZEROS, m) + d
        if d == 0.0:
            return airy_ai_of_sum(offset_from_root(x, c, r), r)
        else:
            return airy_ai_difference(x - c, offset_from_root(x, c, r), r)

    def interval_bounds(self, m: float, d: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``, with ``r = a_m + d``."""
        r = airy_zero(AIRY_AI_ZEROS, m) + d
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: the first zeros, the first zero with a far upper bound, and level crossings.

        - The first 6 zeros: ``d = 0``, with both bounds at 0.3 or 0.9 from the root, so that the interval holds up to 1
          extremum on each side of the root.
        - The first zero and the flat tail: ``m = 1`` and ``d = 0``, with the lower bound up to 1.6 from the root, just
          right of the second zero, and the upper bound up to 64 from the root, where ``Ai`` is about 1e-141.
        - Level crossings on the flat tail: ``m = 1``, with ``d`` from 3 to 10, so that the root lies between 0.66 and
          7.66. The lower bound lies up to 2.5 from the root, right of the crossing on the other side of the maximum,
          and the upper bound up to 32 from the root.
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
                    ParamAxis("d1", 0.4, 1.6, 0.4),
                    ParamAxis("d2", -2.0, 6.0, 0.5, ParamNotation.POW2),
                ),
                summary=(
                    "The root is the first zero. Test problems get harder as the interval reaches further into the "
                    "flat tail on the right."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("m", 1.0, 1.0, 1.0),
                    ParamAxis("d", 3.0, 10.0, 0.5),
                    ParamAxis("d1", 0.5, 2.5, 0.5),
                    ParamAxis("d2", -1.0, 5.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=112,
                summary=(
                    "The root lies on the tail, where the function decays faster than an exponential. Test problems "
                    "get harder as the interval reaches further right."
                ),
            ),
        )

    def is_param_tuple_valid(self, m: float, d: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (is_valid_airy_zero_index(m) and d1 > 0.0 and d2 > 0.0):
            return False
        r = airy_zero(AIRY_AI_ZEROS, m) + d
        lower, upper = self.interval_bounds(m, d, d1, d2)
        if lower < LOWEST_BOUND_OF_AI_AND_BI_FORMULAS:
            return False
        elif d == 0.0:
            return is_only_zero_in_interval(AIRY_AI_ZEROS, m, lower, upper)
        elif m != 1.0 or not _X_OF_LAST_MAXIMUM < r <= HIGHEST_ROOT_OF_AI_AND_BI_FORMULAS or lower <= AIRY_AI_ZEROS[0]:
            return False
        else:
            # Ai is positive right of its first zero, and has 1 maximum there
            return airy_ai_and_derivative(lower)[0] > airy_ai_and_derivative(r)[0]

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(
            params={"m": 1.0, "d": 4.0, "d1": 1.0, "d2": 4.0}, x=AIRY_AI_ZEROS[0] + 4.0, c=0.0, expected=0.0
        ),
        # Ai(a_1 + 1)
        FormulaTestCase.value(
            params={"m": 1.0, "d": 0.0, "d1": 1.0, "d2": 4.0},
            x=AIRY_AI_ZEROS[0] + 1.0,
            c=0.0,
            expected=0.5052317484966368,
        ),
        # Ai(a_2 + 0.5)
        FormulaTestCase.value(
            params={"m": 2.0, "d": 0.0, "d1": 1.0, "d2": 1.0},
            x=AIRY_AI_ZEROS[1] + 0.5,
            c=0.0,
            expected=-0.3403517013727959,
        ),
        # Ai(a_1 + 6) - Ai(a_1 + 4)
        FormulaTestCase.value(
            params={"m": 1.0, "d": 4.0, "d1": 1.0, "d2": 4.0},
            x=AIRY_AI_ZEROS[0] + 6.0,
            c=0.0,
            expected=-0.05545863600162828,
        ),
        FormulaTestCase.invalid(params={"m": 0.0, "d": 0.0, "d1": 0.5, "d2": 0.5}),  # not an integer from 1 to 6
        FormulaTestCase.invalid(params={"m": 7.0, "d": 0.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m": 1.5, "d": 0.0, "d1": 0.5, "d2": 0.5}),
        FormulaTestCase.invalid(params={"m": 1.0, "d": 0.0, "d1": 0.0, "d2": 0.5}),  # the root on a bound
        FormulaTestCase.invalid(params={"m": 1.0, "d": 0.0, "d1": 0.5, "d2": 0.0}),
        FormulaTestCase.invalid(params={"m": 1.0, "d": 0.0, "d1": 2.5, "d2": 0.5}),  # the next zero inside
        FormulaTestCase.invalid(params={"m": 2.0, "d": 0.0, "d1": 0.5, "d2": 2.5}),
        FormulaTestCase.invalid(params={"m": 1.0, "d": 0.5, "d1": 0.25, "d2": 1.0}),  # left of the last maximum
        FormulaTestCase.invalid(params={"m": 1.0, "d": 2.0, "d1": 1.75, "d2": 1.0}),  # Ai crosses the level twice
        FormulaTestCase.invalid(params={"m": 1.0, "d": 4.0, "d1": 5.0, "d2": 1.0}),  # the first zero inside
        FormulaTestCase.invalid(params={"m": 2.0, "d": 4.0, "d1": 1.0, "d2": 1.0}),
        FormulaTestCase.invalid(params={"m": 1.0, "d": 11.0, "d1": 1.0, "d2": 1.0}),  # the root above 8
        FormulaTestCase.interval_bounds(
            params={"m": 2.0, "d": 0.0, "d1": 0.5, "d2": 1.0},
            expected=(AIRY_AI_ZEROS[1] - 0.5, AIRY_AI_ZEROS[1] + 1.0),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class AiryFunctionAiPresentation(FormulaPresentation, formula=AiryFunctionAi):
    """This class declares what a reader sees of `AiryFunctionAi`."""

    param_presentations = (
        ParamPresentation(
            "m",
            latex_symbol="m",
            meaning=r"The index of the zero $a_{\param{m}}$ of $\operatorname{Ai}$, counted from the right.",
        ),
        ParamPresentation(
            "d", latex_symbol="d", meaning=r"The root's offset from the zero $a_{\param{m}}$, at $\c = 0$."
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = ((r"\tmp{r}", r"a_{\param{m}} + \param{d}"),)
    expression = (
        r"\begin{cases} \operatorname{Ai}(\x - \c) & \text{if } \param{d} = 0 \\ "
        r"\operatorname{Ai}(\x - \c) - \operatorname{Ai}(\tmp{r}) & \text{otherwise} \end{cases}"
    )
    interval = r"[a_{\param{m}} + \param{d} - \param{d1}, a_{\param{m}} + \param{d} + \param{d2}]"
    summary = (
        "The Airy function Ai, with 1 root: one of its first zeros, or a crossing of a level on its tail, which decays "
        "faster than an exponential."
    )
    notes = (
        r"$\operatorname{Ai}$ is a solution of $y'' = \x y$. It oscillates for $\x < 0$, and its zeros are $a_1 = "
        r"-2.3381$, $a_2 = -4.0879$, $a_3 = -5.5206$ and so on, to the left. Its last maximum, 0.5357, lies at $\x = "
        r"-1.0188$.",
        root_moves_by_c_note(r"\tmp{r}"),
        offset_from_root_note(r"\tmp{r}"),
        r"Next to the root, the formula sums the Taylor series of $\operatorname{Ai}$ about $\tmp{r}$, so that it "
        r"keeps full precision there. At $\param{d} = 0$, it subtracts no level, because $\operatorname{Ai}(\tmp{r})$ "
        r"differs from 0 only through the rounding of the zero to a float.",
    )
    param_conditions = (
        r"$\param{m}$ is an integer from 1 to 6",
        r"$\param{d1} > 0$ and $\param{d2} > 0$",
        r"the interval lies above $-11.5$",
        r"for $\param{d} = 0$, the interval holds no other zero of $\operatorname{Ai}$",
        r"for $\param{d} \ne 0$, $\param{m} = 1$, and the root lies between the last maximum of $\operatorname{Ai}$ "
        r"and 8",
        r"for $\param{d} \ne 0$, the lower bound lies right of $a_1$, and $\operatorname{Ai}$ is above the level "
        r"$\operatorname{Ai}(a_1 + \param{d})$ at the lower bound, so that the interval holds 1 root",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
