"""This formula is the Lanczos kernel, a sinc function that fades out and then stays 0, minus its value at a root."""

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
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.double_double import DoubleDouble, dd_sub, two_sum
from sunnbear._core.utils.math_functions import dd_lanczos_kernel

# For a root closer to the top of the hump than this, the range of c is too narrow.
_LOWEST_DISTANCE_FROM_TOP = 2.0**-20


class LanczosKernelParamConditions(ParamConditionsEnum):
    """`LanczosKernelParamConditions` holds the conditions on the parameters of `LanczosKernel`."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    ROOT_IS_INSIDE_KERNEL_AND_INTERVAL = (
        r"$0 < \tmp{r_0} < \min(\param{n}, \param{n} + \param{d})$, so that the root lies inside the kernel and inside "
        r"the interval; extremely close to the end of a large kernel, $\tmp{r_0}$ rounds to that end in float64"
    )
    ROOT_IS_AWAY_FROM_TOP_OF_HUMP = (
        rf"$\tmp{{r_0}} \ge 2^{{-20}}$, so that the root lies away from the top of the central hump, "
        rf"{c_range_too_narrow_reason()}"
    )
    FUNCTION_IS_POSITIVE_THEN_NEGATIVE_AT_BOUNDS = (
        r"$f$ is positive at the lower bound and negative at the upper bound, for $\c = 0$; if the interval reaches "
        r"beyond the kernel, where $\fn{L}$ is 0, this requires a level $\fn{L}(\tmp{r_0})$ above 0, so $f$ has no "
        r"root beyond the kernel"
    )


class LanczosKernel(Formula):
    """`LanczosKernel` is ``L_n(x - c) - L_n(r0)`` on ``[0, n + d]``, with the Lanczos kernel ``L_n``.

    ``L_n(x)`` is ``sinc(x)*sinc(x/n)`` for ``|x| < n``, and 0 elsewhere, with ``sinc(x) = sin(pi*x)/(pi*x)``.

    The kernel has a central hump of height 1 at 0, and is 0 at every nonzero integer. Between those zeros, it has small
    waves, which lie below and above 0 in turn, and get smaller toward the end of the kernel at ``n``.

    Both factors are 0 at ``|x| = n``, so the kernel reaches 0 with a slope of 0, and then stays 0.

    - ``n`` is the size of the kernel, an integer of at least 1.
    - ``r`` sets the root ``r0`` at ``c = 0``: ``r0 = r`` for a positive ``r``, and ``r0 = n + r`` for a negative one,
      which places the root at a distance ``-r`` before the end of the kernel.
    - ``d`` is how far the interval reaches beyond the end of the kernel. With a negative ``d``, the interval stops
      before that end.

    A tuple is valid only when the root lies inside the kernel and inside the interval, at least
    `_LOWEST_DISTANCE_FROM_TOP` from the top of the hump, and the function has opposite signs at both bounds.

    ``r0`` is rounded to float64, so for a negative ``r`` close to 0, ``n + r`` can round to ``n``, which is not valid.

    Beyond the kernel, ``L_n`` is 0, so the function is ``-L_n(r0)``. An interval that reaches beyond the kernel
    therefore needs a level ``L_n(r0)`` above 0, so the root lies on the central hump, or on a wave above 0: between an
    even integer and the next odd one.

    ``c`` shifts x, so every root moves by ``c``.

    The 2 values of ``L_n`` are subtracted as double-doubles, because they nearly cancel next to a root close to the top
    of the hump or to the end of the kernel, where the kernel is nearly flat.

    References:
        - Duchon, C. E. (1979). Lanczos filtering in one and two dimensions. Journal of Applied Meteorology 18(8),
          1016-1022, for low-pass filters whose weights have the form of this kernel.
          https://doi.org/10.1175/1520-0450(1979)018%3C1016:LFIOAT%3E2.0.CO;2
    """

    number = (2, 7, 1, 4)
    name = "Lanczos kernel"
    stable_id = "dzlian8m"
    param_names = ("n", "r", "d")
    param_conditions = (LanczosKernelParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, d: float) -> float:
        """Evaluate ``L_n(x - c) - L_n(r0)``."""
        if r > 0.0:
            r0 = r
        else:
            r0 = n + r
        kernel_at_x_minus_c = dd_lanczos_kernel(two_sum(x, -c), n)
        kernel_at_r0 = dd_lanczos_kernel(DoubleDouble(r0, 0.0), n)
        return dd_sub(kernel_at_x_minus_c, kernel_at_r0).hi

    def interval_bounds(self, n: float, r: float, d: float) -> tuple[float, float]:
        """Return the interval ``[0, n + d]``."""
        return (0.0, n + d)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 1 at the zeros, 2 on the central hump, 1 among the waves, and 1 next to the kernel's end.

        - The zeros: ``r = 1``, where the level is 0, and ``d = -1/2``, with ``n`` up to 2^30. ``n`` is even, because
          the last wave before the end of the kernel lies below 0 only for an even ``n``.
        - Next to the top of the hump: ``r`` from 2^-20 to 2^-2, with ``n`` up to 2^20. ``d`` stops at 2^20, because the
          test problems get easier in a wider interval, where the root lies almost at the lower bound.
        - On the central hump: ``r`` from 0.3 to 1, with ``n`` up to 2^20 and ``d`` up to 2^40. ``r = 1`` is invalid,
          because the level is 0 there, and the function is then 0 beyond the kernel.
        - A level among the small waves: ``r`` from 2 to 100, with ``n`` up to 2^30 and ``d`` up to 2^40. Many tuples
          are invalid: their root lies on a wave below 0, at an integer or outside the kernel. ``r`` stops at 100,
          because the difficulty hardly rises further.
        - Next to the end of the kernel: ``r`` from -2^-2 to -2^-40, with ``n`` up to 2^20 + 1. ``d`` stops at 2^30,
          because the test problems get easier in a wider interval.

          ``n`` is odd, because the last wave before the end of the kernel lies above 0 only for an odd ``n``.
        """
        n_up_to_2_pow_20_axis = ParamAxis("n", 0.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER)
        d_up_to_2_pow_40_axis = ParamAxis("d", 0.0, 40.0, 0.5, ParamNotation.POW2)
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_EVEN_INTEGER),
                    ParamAxis("r", 1.0, 1.0, 1.0),
                    ParamAxis("d", -0.5, -0.5, 1.0),
                ),
                summary=(
                    "The level is 0, so the roots are the zeros of the kernel itself. The interval stops just before "
                    "the end of the kernel. The more waves it holds, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    n_up_to_2_pow_20_axis,
                    ParamAxis("r", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("d", 0.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=90,
                summary=(
                    "The root lies close to the top of the central hump, where the function is nearly flat. An even "
                    "wider interval would give easier test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(n_up_to_2_pow_20_axis, ParamAxis("r", 0.3, 1.0, 0.05), d_up_to_2_pow_40_axis),
                n_tuples=100,
                summary=(
                    "The root lies on the central hump, and the interval can reach extremely far into the part where "
                    "the kernel is 0. The wider the interval, the harder the test problems tend to be."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 2.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_INTEGER),
                    ParamAxis("r", 2.0, 100.0, 0.25),
                    d_up_to_2_pow_40_axis,
                ),
                n_tuples=400,
                summary=(
                    "The level lies at the height of one of the small waves beside the central hump, and also crosses "
                    "the hump and the higher waves before that wave. The wider the interval, the harder the test "
                    "problems tend to be. Crossing even more waves would hardly make them harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 20.0, 1.0, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("r", -40.0, -2.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("d", 0.0, 30.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=160,
                summary=(
                    "The root lies close to the end of the kernel, where the function flattens out to a constant. The "
                    "closer to the end, the harder the test problems. An even wider interval would make them "
                    "easier."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, r: float, d: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LanczosKernelParamConditions
        if not (n >= 1.0 and n == math.floor(n)):
            return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)

        if r > 0.0:
            r0 = r
        else:
            r0 = n + r
        if not 0.0 < r0 < min(n, n + d):
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_KERNEL_AND_INTERVAL)
        elif not r0 >= _LOWEST_DISTANCE_FROM_TOP:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_AWAY_FROM_TOP_OF_HUMP)
        elif not self._has_opposite_signs_at_bounds(n, r, d):
            return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_POSITIVE_THEN_NEGATIVE_AT_BOUNDS)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        # L_1(x) = sinc(x)^2, which is 4/pi^2 at the root 1/2
        FormulaTestCase.value(
            params={"n": 1.0, "r": 0.5, "d": 1.0}, x=0.0, c=0.0, expected=1.0 - 4.0 / math.pi**2
        ),  # the top of the hump
        FormulaTestCase.value(params={"n": 1.0, "r": 0.5, "d": 1.0}, x=0.5, c=0.0, expected=0.0),  # the root
        FormulaTestCase.value(params={"n": 1.0, "r": 0.5, "d": 1.0}, x=0.75, c=0.25, expected=0.0),  # c moves the root
        FormulaTestCase.value(
            params={"n": 1.0, "r": 0.5, "d": 1.0}, x=1.5, c=0.0, expected=-4.0 / math.pi**2
        ),  # beyond the kernel
        # a negative r places the root at 1 - 1/4, where sinc(3/4)^2 = 8/(9*pi^2)
        FormulaTestCase.value(params={"n": 1.0, "r": -0.25, "d": 1.0}, x=0.75, c=0.0, expected=0.0),
        FormulaTestCase.value(
            params={"n": 1.0, "r": -0.25, "d": 1.0}, x=0.0, c=0.0, expected=1.0 - 8.0 / (9.0 * math.pi**2)
        ),
        # the level is 0, and L_2(3/2) = sinc(3/2)*sinc(3/4) = -4*sqrt(2)/(9*pi^2)
        FormulaTestCase.value(
            params={"n": 2.0, "r": 1.0, "d": -0.5}, x=1.5, c=0.0, expected=-4.0 * math.sqrt(2.0) / (9.0 * math.pi**2)
        ),
        FormulaTestCase.invalid(params={"n": 0.0, "r": 0.5, "d": 1.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "r": 0.5, "d": 1.0}),
        FormulaTestCase.invalid(params={"n": 1.0, "r": 0.0, "d": 1.0}),  # the root at the end of the kernel
        FormulaTestCase.invalid(params={"n": 1.0, "r": -1.0, "d": 1.0}),  # the root at the lower bound
        FormulaTestCase.invalid(params={"n": 5.0, "r": 2.0**-21, "d": 1.0}),  # the root too close to the top
        FormulaTestCase.invalid(
            params={"n": 2.0**20 + 1.0, "r": -(2.0**-40), "d": 1.0}
        ),  # the root rounds to the end of the kernel
        FormulaTestCase.invalid(params={"n": 1.0, "r": 2.5, "d": 4.0}),  # the root beyond the kernel
        FormulaTestCase.invalid(params={"n": 4.0, "r": 2.5, "d": -2.0}),  # the root beyond the interval
        FormulaTestCase.invalid(params={"n": 4.0, "r": 2.0, "d": 1.0}),  # a level of 0, and f is 0 beyond the kernel
        FormulaTestCase.invalid(params={"n": 4.0, "r": 1.5, "d": 1.0}),  # the root on a wave below 0
        FormulaTestCase.invalid(params={"n": 4.0, "r": 2.25, "d": -1.5}),  # f is positive at both bounds
        FormulaTestCase.interval_bounds(params={"n": 4.0, "r": 2.5, "d": 1.0}, expected=(0.0, 5.0)),
        FormulaTestCase.interval_bounds(params={"n": 2.0, "r": 1.0, "d": -0.5}, expected=(0.0, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LanczosKernelPresentation(FormulaPresentation, formula=LanczosKernel):
    """This class declares what a reader sees of `LanczosKernel`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The size of the kernel, a whole number. The kernel ends at $\param{n}$, and is 0 at every whole "
                r"number from 1 on."
            ),
        ),
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of a root at $\c = 0$. A negative value is measured back from the end of the kernel, so "
                r"the root lies at $\param{n} + \param{r}$."
            ),
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                "How far the interval reaches beyond the end of the kernel. With a negative value, the interval stops "
                "before that end."
            ),
        ),
    )
    definitions = (
        (r"\fn{s}(\x)", r"\frac{\sin(\pi \x)}{\pi \x}"),
        (
            r"\fn{L}(\x)",
            r"\begin{cases} \fn{s}(\x) \, \fn{s}\left(\frac{\x}{\param{n}}\right) & \text{if } |\x| < \param{n} \\ 0 & "
            r"\text{otherwise} \end{cases}",
        ),
        (
            r"\tmp{r_0}",
            r"\begin{cases} \param{r} & \text{if } \param{r} > 0 \\ \param{n} + \param{r} & \text{otherwise} "
            r"\end{cases}",
        ),
    )
    expression = r"\fn{L}(\x - \c) - \fn{L}(\tmp{r_0})"
    interval = r"[0, \param{n} + \param{d}]"
    summary = (
        "The Lanczos kernel, which is used to resize images, minus a level. The kernel is a sinc function that fades "
        r"out: a central hump, with small waves beside it if $\param{n} > 1$, and exactly 0 from its end on. The "
        "interval holds from 1 to very many roots."
    )
    notes = (
        r"$\fn{s}$ is the normalized sinc function, with its limit $\fn{s}(0) = 1$.",
        r"Image software calls the size of the kernel $a$, not $\param{n}$. In this catalog, $a$ is always the lower "
        r"bound of an interval.",
        every_root_moves_by_c_note(),
        r"The 2 values of $\fn{L}$ are computed and subtracted with about 32 digits, so that $f$ is not exactly 0 at "
        r"the floats next to a root, even where the kernel is nearly flat: close to the top of the hump, and close to "
        r"the end of the kernel.",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
