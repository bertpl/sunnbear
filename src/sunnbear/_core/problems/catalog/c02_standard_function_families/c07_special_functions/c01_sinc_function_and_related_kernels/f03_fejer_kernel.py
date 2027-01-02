"""This formula is the Fejér kernel minus a level, ``(sin(n*u/2)/(n*sin(u/2)))^2 - d`` at ``u = x - c``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason, every_root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import fejer_kernel_minus_level

# For an n above `_HIGHEST_N`, the peaks are so narrow that the range of c gets too narrow. As n rises, this happens
# first for a level close to 1.
_HIGHEST_N = 2.0**20
# `_HIGHEST_M` keeps x within the verified range of `fejer_kernel_minus_level`.
_HIGHEST_M = 2.0**24
# For a level below `_LOWEST_LEVEL`, the 2 roots around a zero of the kernel lie so close together that the range of c
# is too narrow.
_LOWEST_LEVEL = 2.0**-40


class FejerKernelParamConditions(ParamConditionsEnum):
    """`FejerKernelParamConditions` holds the conditions on the parameters of `FejerKernel`."""

    N_IS_INTEGER_IN_RANGE = (
        rf"$\param{{n}}$ is an integer from 2 to $2^{{20}}$, so that the peaks are wide enough at every level, "
        rf"{c_range_too_narrow_reason()}"
    )
    M_IS_INTEGER_IN_RANGE = (
        r"$\param{m}$ is an integer from 0 to $2^{24}$, the highest value for which the computation is verified"
    )
    LEVEL_IS_IN_RANGE = (
        r"$0 < \param{d} < 1$, and $\param{d} > \frac{1}{\param{n}^2}$ if $\param{n}$ is odd: the kernel is then "
        r"$\frac{1}{\param{n}^2}$ at the upper bound, and must lie below the level there"
    )
    LEVEL_IS_AWAY_FROM_0 = (
        rf"$\param{{d}} \ge 2^{{-40}}$, so that the level lies away from 0, the lowest value of the kernel, "
        rf"{c_range_too_narrow_reason()}"
    )


class FejerKernel(Formula):
    """`FejerKernel` is ``F_n(x - c) - d`` on ``[0, (2*m + 1)*pi]``, with ``F_n(x) = (sin(n*x/2)/(n*sin(x/2)))^2``.

    ``F_n`` comes from the averages of the partial sums of a Fourier series. It has the period ``2*pi``, with a peak of
    height 1 at each multiple of ``2*pi``.

    Between 2 peaks, it has ``n - 1`` evenly spaced zeros, and ``n - 2`` small waves between those zeros. It is never
    negative, so it touches 0 at each zero without crossing it.

    - ``n`` is an integer from 2 to `_HIGHEST_N`. The larger it is, the narrower the peaks, and the more waves lie
      between them. At ``n = 1``, the kernel would be the constant 1.
    - ``m`` sets the length of the interval, which starts on the top of a peak, and holds ``m`` further peaks. ``m``
      is an integer from 0 to `_HIGHEST_M`. The interval ends halfway between the last peak and the next one.
    - ``d`` is the level, at least `_LOWEST_LEVEL` and below 1.

    At the upper bound, ``F_n`` is 0 for an even ``n``, and ``1/n^2`` for an odd ``n``. A tuple is valid only when this
    value is below ``d``, so that the function changes sign on the interval.

    ``c`` shifts x, so every root moves by ``c``.

    The formula subtracts the level with `fejer_kernel_minus_level`, in double-double arithmetic, because a float64
    subtraction would give exactly 0 at several neighboring floats around a root.

    References:
        - Zygmund, A. (2003). Trigonometric Series, 3rd edition. Cambridge University Press.
          https://doi.org/10.1017/CBO9781316036587
        - NIST Digital Library of Mathematical Functions, §1.15(iii), for the kernel scaled to peaks of another height.
          https://dlmf.nist.gov/1.15.iii
    """

    number = (2, 7, 1, 3)
    name = "Fejér kernel"
    stable_id = "r4jytt7t"
    param_names = ("n", "m", "d")
    param_conditions = (FejerKernelParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, m: float, d: float) -> float:
        """Evaluate ``F_n(x - c) - d``."""
        return fejer_kernel_minus_level(x - c, n, d)

    def interval_bounds(self, n: float, m: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, (2*m + 1)*pi]``."""
        return (0.0, (2.0 * m + 1.0) * math.pi)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: a level on 1 peak, a level across many peaks, and levels among and below the small waves.

        - A level on 1 peak: ``m = 0``, and ``d`` from 0 to 1, with ``n`` up to 2^20. Both ends of ``d`` are invalid.
        - A level across many peaks: the same levels and the same ``n``, with ``m`` from 1 to 2^24.
        - A level among the small waves: ``d`` from 2^-40 to 2^-5, with ``m`` from 0 to 2^20, and ``n`` up to 2^20. The
          tuples with an odd ``n`` and a level of at most ``1/n^2`` are invalid.
        - A level below every small wave: ``d`` from 2^-40 to 2^-21. ``n`` stops at 2^10, because the lowest small waves
          have a height of about ``1/n^2``. ``m`` stops at 4, because the test problems get easier with more peaks.

          ``n`` is even, because the kernel lies above these levels at the upper bound for an odd ``n``.
        """
        n_up_to_2_pow_20_axis = ParamAxis("n", 1.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER)
        level_on_peak_axis = ParamAxis("d", 0.0, 1.0, 0.05)
        return (
            ParamProductGrid(
                axes=(n_up_to_2_pow_20_axis, ParamAxis("m", 0.0, 0.0, 1.0), level_on_peak_axis),
                n_tuples=90,
                summary=(
                    "The interval holds 1 peak, and the level crosses its flank. A low level also crosses small waves "
                    "beside the peak, if there are any that high."
                ),
            ),
            ParamProductGrid(
                axes=(
                    n_up_to_2_pow_20_axis,
                    ParamAxis("m", 0.0, 24.0, 1.0, ParamNotation.POW2),
                    level_on_peak_axis,
                ),
                n_tuples=110,
                summary=(
                    "The interval holds from a few to an extremely large number of peaks, and the level crosses each "
                    "of them."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 2.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    # the start of the axis rounds to m = 0
                    ParamAxis("m", -2.0, 20.0, 1.0, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("d", -40.0, -5.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The level lies at the height of the small waves between the peaks, or below them. The number of "
                    "waves that the level crosses goes from 0 to an extremely large number. Unless the level lies "
                    "below every wave, test problems with more waves are harder."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 10.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_EVEN_INTEGER),
                    ParamAxis("m", 0.0, 4.0, 1.0),
                    ParamAxis("d", -40.0, -21.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=80,
                summary=(
                    "The level lies below every small wave, so 2 roots lie close together wherever the kernel touches "
                    "0. The lower the level, the harder the test problems. With more waves, the lowest of them would "
                    "lie below the level, and with more peaks, the test problems would be easier."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, m: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = FejerKernelParamConditions
        if not (2.0 <= n <= _HIGHEST_N and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_INTEGER_IN_RANGE)
        elif not (0.0 <= m <= _HIGHEST_M and m == math.floor(m)):
            return ParamTupleValidity.new_invalid(conditions.M_IS_INTEGER_IN_RANGE)

        if n % 2.0 == 1.0:
            # F_n is 1/n^2 at the upper bound
            is_kernel_below_level_at_upper_bound = d > 1.0 / (n * n)
        else:
            # F_n is 0 at the upper bound, below every level
            is_kernel_below_level_at_upper_bound = True
        if not (0.0 < d < 1.0 and is_kernel_below_level_at_upper_bound):
            return ParamTupleValidity.new_invalid(conditions.LEVEL_IS_IN_RANGE)
        elif not d >= _LOWEST_LEVEL:
            return ParamTupleValidity.new_invalid(conditions.LEVEL_IS_AWAY_FROM_0)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # F_2(x) = (1 + cos(x))/2, with a peak at 0 and a zero at pi
        FormulaTestCase.value(params={"n": 2.0, "m": 0.0, "d": 0.25}, x=0.0, c=0.0, expected=0.75),
        FormulaTestCase.value(params={"n": 2.0, "m": 0.0, "d": 0.25}, x=math.pi, c=0.0, expected=-0.25),
        FormulaTestCase.value(params={"n": 2.0, "m": 0.0, "d": 0.5}, x=0.5 * math.pi, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"n": 2.0, "m": 1.0, "d": 0.25}, x=2.0 * math.pi, c=0.0, expected=0.75),
        FormulaTestCase.value(params={"n": 2.0, "m": 0.0, "d": 0.5}, x=0.75, c=0.25, expected=0.5 * math.cos(0.5)),
        # F_3(x) = ((1 + 2*cos(x))/3)^2, with a zero at 2*pi/3 and the crest of a small wave at pi
        FormulaTestCase.value(params={"n": 3.0, "m": 0.0, "d": 0.5}, x=2.0 * math.pi / 3.0, c=0.0, expected=-0.5),
        FormulaTestCase.value(params={"n": 3.0, "m": 0.0, "d": 0.5}, x=math.pi, c=0.0, expected=1.0 / 9.0 - 0.5),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 2.5, "m": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 2.0**20 + 1.0, "m": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 2.0, "m": -1.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 2.0, "m": 0.5, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 2.0, "m": 2.0**25, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 2.0, "m": 0.0, "d": 0.0}),  # the kernel touches 0 without crossing it
        FormulaTestCase.invalid(params={"n": 2.0, "m": 0.0, "d": 2.0**-41}),  # the level is too close to 0
        FormulaTestCase.invalid(params={"n": 2.0, "m": 0.0, "d": 1.0}),  # the level of the peaks
        FormulaTestCase.invalid(params={"n": 3.0, "m": 0.0, "d": 0.1}),  # the level is below 1/9
        FormulaTestCase.interval_bounds(params={"n": 2.0, "m": 2.0, "d": 0.5}, expected=(0.0, 5.0 * math.pi)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class FejerKernelPresentation(FormulaPresentation, formula=FejerKernel):
    """This class declares what a reader sees of `FejerKernel`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning="A whole number. The larger it is, the narrower the peaks and the more waves between them.",
        ),
        ParamPresentation(
            "m",
            latex_symbol="m",
            meaning=(
                "The number of further peaks in the interval, which starts on the top of a peak and ends halfway "
                "between its last peak and the next one."
            ),
        ),
        ParamPresentation("d", latex_symbol="d", meaning="The level."),
    )
    definitions = (
        (
            r"\fn{F}(\x)",
            r"\left(\frac{\sin\left(\frac{\param{n} \x}{2}\right)}{\param{n} \sin\left(\frac{\x}{2}\right)}\right)^2",
        ),
    )
    expression = r"\fn{F}(\x - \c) - \param{d}"
    interval = r"[0, (2 \param{m} + 1) \pi]"
    summary = (
        "The Fejér kernel, from the theory of Fourier series, minus a level. The kernel is a row of equal peaks, with "
        r"small waves between them if $\param{n} > 2$. It is never negative: between 2 peaks, it touches 0 without "
        "crossing it. The interval holds from 1 to very many roots."
    )
    notes = (
        r"The Fejér kernel is scaled to peaks of height 1, which lie at the multiples of $2 \pi$. It is often scaled "
        r"to peaks of height $\param{n}$ instead. At a peak, the numerator and the denominator are both 0, so the "
        r"kernel's value is the limit of the quotient.",
        every_root_moves_by_c_note(),
        r"The quotient is computed from the offset of $\x - \c$ from the nearest peak, with about 32 digits, and "
        r"$\param{d}$ is subtracted before the result is rounded, so that the formula keeps full precision next to "
        r"every root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
