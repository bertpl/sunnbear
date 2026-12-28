"""This formula is the Dirichlet kernel minus a level, ``sin(n*u/2)/(n*sin(u/2)) - d`` at ``u = x - c``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note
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
from sunnbear._core.utils.math_functions import dirichlet_kernel_minus_level

# `_HIGHEST_N` and `_HIGHEST_M` keep n and x within the verified range of `dirichlet_kernel_minus_level`.
_HIGHEST_N = 2.0**24
_HIGHEST_M = 2.0**24


class DirichletKernelParamConditions(ParamConditionsEnum):
    """`DirichletKernelParamConditions` holds the conditions on the parameters of `DirichletKernel`."""

    N_IS_ODD_INTEGER_IN_RANGE = r"$\param{n}$ is an odd integer from 3 to $2^{24}$"
    M_IS_INTEGER_IN_RANGE = r"$\param{m}$ is an integer from 0 to $2^{24}$"
    LEVEL_IS_IN_RANGE = (
        r"$0 \le \param{d} < 1$, and $\param{d} > \frac{1}{\param{n}}$ if $\param{n} - 1$ is a multiple of 4: the "
        r"kernel is then $\frac{1}{\param{n}}$ at the upper bound, and must lie below the level there"
    )


class DirichletKernel(Formula):
    """`DirichletKernel` is ``D_n(x - c) - d`` on ``[0, (2*m + 1)*pi]``, with ``D_n(x) = sin(n*x/2)/(n*sin(x/2))``.

    ``D_n`` is the periodic counterpart of the sinc function. It has the period ``2*pi``, with a peak of height 1 at
    each multiple of ``2*pi``. Between 2 peaks, it has ``n - 1`` evenly spaced zeros, and small waves between them.

    - ``n`` is an odd integer from 3 to 2^24. The larger it is, the narrower the peaks, and the more waves lie between
      them.
    - ``m`` sets the length of the interval, which starts on the top of a peak, and holds ``m`` further peaks. ``m``
      is an integer from 0 to 2^24. The interval ends halfway between the last peak and the next one.
    - ``d`` is the level, at least 0 and below 1.

    At the upper bound, ``D_n`` is ``1/n`` for ``n = 5, 9, 13, ...`` and ``-1/n`` for ``n = 3, 7, 11, ...``. A tuple is
    valid only when this value is below ``d``, so that the function changes sign on the interval.

    ``c`` shifts x, so every root moves by ``c``.

    The formula subtracts the level with `dirichlet_kernel_minus_level`, in double-double arithmetic, because a float64
    subtraction would give exactly 0 at several neighboring floats around a root.

    References:
        - Zygmund, A. (2003). Trigonometric Series, 3rd edition. Cambridge University Press.
          https://doi.org/10.1017/CBO9781316036587
    """

    number = (2, 7, 1, 2)
    name = "Dirichlet kernel"
    stable_id = "je3xr7hh"
    param_names = ("n", "m", "d")
    param_conditions = (DirichletKernelParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, m: float, d: float) -> float:
        """Evaluate ``D_n(x - c) - d``."""
        return dirichlet_kernel_minus_level(x - c, n, d)

    def interval_bounds(self, n: float, m: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, (2*m + 1)*pi]``."""
        return (0.0, (2.0 * m + 1.0) * math.pi)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: the zeros, a level on 1 peak, a level across many peaks, and a level among the small waves.

        - The zeros: ``d = 0``, with up to 4 further peaks.
        - A level on 1 peak: ``m = 0``, and ``d`` from 0.05 to 0.95.
        - A level across many peaks: the same levels, with ``m`` from 1 to 2^20, and ``n`` up to 2^12.
        - A level among the small waves: ``d`` from 2^-20 to 2^-5, with up to 4 further peaks.

        In every recipe except the one across many peaks, ``n`` stops at 2^20, because at 2^24 the peaks are so narrow
        that the range of ``c`` is too small for a valid test problem.
        """
        n_up_to_2_pow_20_axis = ParamAxis("n", 1.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER)
        return (
            ParamProductGrid(
                axes=(n_up_to_2_pow_20_axis, ParamAxis("m", 0.0, 4.0, 1.0), ParamAxis("d", 0.0, 0.0, 1.0)),
                summary="The level is 0, so every wave between the peaks crosses it.",
            ),
            ParamSubsetGrid(
                axes=(n_up_to_2_pow_20_axis, ParamAxis("m", 0.0, 0.0, 1.0), ParamAxis("d", 0.05, 0.95, 0.05)),
                n_tuples=130,
                summary=(
                    "The interval holds 1 peak, and the level crosses its flank. A low level also crosses the highest "
                    "of the small waves beside it."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 12.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("m", 0.0, 20.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", 0.05, 0.95, 0.05),
                ),
                n_tuples=181,
                summary=(
                    "The interval holds from a few to an extremely large number of peaks, and the level crosses each "
                    "of them."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    n_up_to_2_pow_20_axis,
                    ParamAxis("m", 0.0, 4.0, 1.0),
                    ParamAxis("d", -20.0, -5.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=150,
                summary=(
                    "The level lies at the height of the small waves between the peaks. The number of waves that the "
                    "level crosses goes from 0 to an extremely large number. Test problems with more waves are harder."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, m: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = DirichletKernelParamConditions
        if not (3.0 <= n <= _HIGHEST_N and n % 2.0 == 1.0):
            return ParamTupleValidity.new_invalid(conditions.N_IS_ODD_INTEGER_IN_RANGE)
        elif not (0.0 <= m <= _HIGHEST_M and m == math.floor(m)):
            return ParamTupleValidity.new_invalid(conditions.M_IS_INTEGER_IN_RANGE)

        if n % 4.0 == 1.0:
            # D_n is 1/n at the upper bound
            is_kernel_below_level_at_upper_bound = d > 1.0 / n
        else:
            # D_n is -1/n at the upper bound, below every level
            is_kernel_below_level_at_upper_bound = True
        if not (0.0 <= d < 1.0 and is_kernel_below_level_at_upper_bound):
            return ParamTupleValidity.new_invalid(conditions.LEVEL_IS_IN_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # D_3(x) = (1 + 2*cos(x))/3, with a peak at 0 and a zero at 2*pi/3
        FormulaTestCase.value(params={"n": 3.0, "m": 0.0, "d": 0.0}, x=0.0, c=0.0, expected=1.0),
        FormulaTestCase.value(params={"n": 3.0, "m": 0.0, "d": 0.0}, x=2.0 * math.pi / 3.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"n": 3.0, "m": 0.0, "d": 0.0}, x=math.pi, c=0.0, expected=-1.0 / 3.0),
        FormulaTestCase.value(params={"n": 3.0, "m": 1.0, "d": 0.5}, x=2.0 * math.pi, c=0.0, expected=0.5),
        FormulaTestCase.value(
            params={"n": 3.0, "m": 0.0, "d": 0.5}, x=0.75, c=0.25, expected=(4 * math.cos(0.5) - 1) / 6
        ),
        # D_5(pi) = 1/5
        FormulaTestCase.value(params={"n": 5.0, "m": 0.0, "d": 0.5}, x=math.pi, c=0.0, expected=-0.3),
        FormulaTestCase.invalid(params={"n": 1.0, "m": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 4.0, "m": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 2.0**24 + 1.0, "m": 0.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": -1.0, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": 0.5, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": 2.0**25, "d": 0.5}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": 0.0, "d": -0.5}),
        FormulaTestCase.invalid(params={"n": 3.0, "m": 0.0, "d": 1.0}),
        FormulaTestCase.invalid(params={"n": 5.0, "m": 0.0, "d": 0.1}),  # the level is below 1/5
        FormulaTestCase.interval_bounds(params={"n": 3.0, "m": 2.0, "d": 0.0}, expected=(0.0, 5.0 * math.pi)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DirichletKernelPresentation(FormulaPresentation, formula=DirichletKernel):
    """This class declares what a reader sees of `DirichletKernel`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning="An odd number. The larger it is, the narrower the peaks and the more waves between them.",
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
            r"\frac{\sin\left(\frac{\param{n} \x}{2}\right)}{\param{n} \sin\left(\frac{\x}{2}\right)}",
        ),
    )
    expression = r"\fn{F}(\x - \c) - \param{d}"
    interval = r"[0, (2 \param{m} + 1) \pi]"
    summary = (
        "The Dirichlet kernel, from the theory of Fourier series, minus a level. The kernel is the periodic "
        "counterpart of the sinc function: a row of equal peaks with small waves between them. The interval holds "
        "from 1 to very many roots."
    )
    notes = (
        r"The Dirichlet kernel is scaled to peaks of height 1, which lie at the multiples of $2 \pi$. There, the "
        r"numerator and the denominator are both 0, so the kernel's value is the limit of the quotient.",
        every_root_moves_by_c_note(),
        r"The quotient is computed from the offset of $\x - \c$ from the nearest peak, with about 32 digits, and "
        r"$\param{d}$ is subtracted before the result is rounded, so that the formula keeps full precision next to "
        r"every root.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
