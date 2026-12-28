"""This formula is the logarithm of the gamma function's absolute value, minus its value at the root."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.shift_or_stretch_helpers import (
    shifted_or_stretched_position_and_offsets,
)
from sunnbear._core.problems.catalog.presentation_notes import root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.double_double import DoubleDouble, dd_sub, two_sum
from sunnbear._core.utils.math_functions import dd_log_abs_gamma

from .extremum_locations_and_pole_offset import EXTREMUM_LOCATIONS, POLE_OFFSET


class LogGammaFunctionParamConditions(ParamConditionsEnum):
    """`LogGammaFunctionParamConditions` holds the conditions on the parameters of `LogGammaFunction`."""

    N_AND_M_ARE_INTEGERS_IN_RANGE = r"$\param{n}$ and $\param{m}$ are integers from 0 to 16"
    ROOT_IS_INSIDE_INTERVAL = r"$0 < |\param{d}| < \param{width}$, so that the root lies inside the interval"
    INTERVAL_HOLDS_M_POLES = r"the interval holds exactly $\param{m}$ poles"
    INTERVAL_WITH_POLES_HOLDS_SIGN_CHANGE = (
        r"if $\param{m} > 0$, then $\param{n} = 0$ and $\param{d} > 0$, and $f$ is negative at the lower bound, for "
        r"$\c = 0$"
    )


class LogGammaFunction(Formula):
    """`LogGammaFunction` is ``F(u) - F(r)`` with ``F(u) = ln|Gamma(u)|``, on an interval bounded by an extremum.

    ``F`` rises to infinity at each pole of the gamma function, at 0 and at every negative integer. Between 2
    neighboring poles, and right of 0, ``F`` is convex, with its minimum at an extremum ``e_n`` of the gamma function.

    For a large ``u``, ``F`` grows a little faster than a line.

    The parameters ``n``, ``d`` and ``width`` are those of `GammaFunction`:

    - ``n`` picks the extremum ``e_n``, from `EXTREMUM_LOCATIONS`.
    - ``d`` is the root's offset from the extremum, at ``c = 0``: the root is ``r = e_n + d``.
    - ``width`` is the distance from the extremum to the far bound: the interval is ``[e_n, e_n + width]`` for
      ``d > 0`` and ``[e_n - width, e_n]`` for ``d < 0``.

    ``m`` is the number of poles in the interval. If ``m > 0``, the lower bound is the extremum ``e_m``, left of those
    poles; ``n`` is then 0, and ``d`` is positive.

    A tuple is valid only when the interval holds the root and exactly ``m`` poles, and the value of ``F`` at the bound
    that is an extremum lies below the level ``F(r)``. With ``m = 0``, the root at ``r`` is then the only one.

    ``c`` moves the root to ``x = r + c``. ``u`` is ``x - c``, unless that shift would move a neighboring pole toward
    the root; ``u`` is then x, stretched about that pole.

    With ``m = 0``, no pole therefore comes closer to the interval. A pole that entered the interval would add roots
    without changing the signs at the bounds, because ``F`` rises to infinity on both sides of a pole.

    The poles lie `POLE_OFFSET` right of the integers, so that the function is finite at every x: the formula computes
    ``F(u)`` as ``ln|Gamma(u - POLE_OFFSET)|``.

    The 2 values of ``F`` are subtracted as double-doubles, because they nearly cancel next to a root close to an
    extremum.

    References:
        - NIST Digital Library of Mathematical Functions, §5.2(i), for the definition of the gamma function, and
          §5.4(iii) for its extrema. https://dlmf.nist.gov/5.2
    """

    number = (2, 7, 2, 4)
    name = "Log-gamma function"
    stable_id = "ejnu5xnn"
    param_names = ("n", "m", "d", "width")
    param_conditions = (LogGammaFunctionParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, m: float, d: float, width: float) -> float:
        """Evaluate ``F(u) - F(r)`` at ``r = e_n + d``."""
        r = EXTREMUM_LOCATIONS[int(n)] + d
        # the function is stretched about its pole at -n for c > 0, and about its pole at 1 - n, if n > 0, for c < 0
        if n == 0.0:
            upper_end = math.inf
        else:
            upper_end = 1.0
        _, _, offset = shifted_or_stretched_position_and_offsets(x + n, c, r + n, upper_end)
        # offset is the offset of u from r, so u = r + offset. u is never on a moved pole:
        #
        # - the interval holds poles only for m > 0, and r is then above 1.46;
        # - next to a pole, u is at most about 0, so |offset| is above 1;
        # - a float64 above 1 in magnitude is a multiple of 2^-52, so r, offset and their sum u are multiples of 2^-52
        #   too, but a moved pole is not.
        log_gamma_at_u = dd_log_abs_gamma(dd_sub(two_sum(r, offset), POLE_OFFSET))
        log_gamma_at_r = dd_log_abs_gamma(dd_sub(DoubleDouble(r, 0.0), POLE_OFFSET))
        return dd_sub(log_gamma_at_u, log_gamma_at_r).hi

    def interval_bounds(self, n: float, m: float, d: float, width: float) -> tuple[float, float]:
        """Return the interval between an extremum and the far bound.

        The extremum is ``e_n``, or ``e_m`` for ``m > 0``. The far bound lies at a distance ``width`` from ``e_n``.
        """
        extremum = EXTREMUM_LOCATIONS[int(n)]
        if m > 0.0:
            return (EXTREMUM_LOCATIONS[int(m)], extremum + width)
        elif d > 0.0:
            return (extremum, extremum + width)
        else:
            return (extremum - width, extremum)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: 2 around the minimum right of 0, 2 around the extrema left of 0, and 1 across poles.

        In every recipe except the one across poles, ``|d|`` goes down to 2^-20, where the root lies next to the
        extremum, as in `GammaFunction`.

        - Right of the minimum: ``d`` up to 2^10 and ``width`` from 1 to 2^20.
        - Left of the minimum: ``width`` from 0.2 to 1.4; at 1.4, the lower bound lies 0.06 from the pole at 0.
        - Right and left of an extremum between 2 poles: ``n`` at the powers of 2 from 1 to 16, with ``width`` up to 0.5
          toward the pole at ``1 - n``, and up to 0.25 toward the pole at ``-n``, which lies closer to the extremum.
        - Across poles: ``m`` from 1 to 16, with ``d`` from 1 to 16 and ``width`` from 2 to 2^20. In the invalid tuples,
          the function lies above the level at the lower bound, or the root lies outside the interval.
        """
        return (
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("m", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, 10.0, 0.5, ParamNotation.POW2),
                    ParamAxis("width", 0.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=160,
                summary=(
                    r"The root lies right of the minimum near $\x = 1.46$, from next to it to far out. "
                    "The closer to the minimum, the harder the test problems."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("m", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, 0.0, 2.0, ParamNotation.NEG_POW2),
                    ParamAxis("width", 0.2, 1.4, 0.4),
                ),
                summary=(
                    r"The root lies left of the minimum near $\x = 1.46$, between it and the pole at 0. The closer to "
                    "the minimum, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("m", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, -2.0, 0.5, ParamNotation.POW2),
                    ParamAxis("width", 0.2, 0.5, 0.05),
                ),
                n_tuples=70,
                summary=(
                    "The interval lies between 2 poles left of 0, and the root lies right of the minimum there. The "
                    "closer to the minimum, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("m", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, -2.0, 0.5, ParamNotation.NEG_POW2),
                    ParamAxis("width", 0.2, 0.25, 0.01),
                ),
                n_tuples=45,
                summary=(
                    "The interval lies between 2 poles left of 0, and the root lies left of the minimum there. The "
                    "closer to the minimum, the harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("m", 1.0, 16.0, 1.0),
                    ParamAxis("d", 0.0, 4.0, 0.25, ParamNotation.POW2),
                    ParamAxis("width", 1.0, 20.0, 0.5, ParamNotation.POW2),
                ),
                n_tuples=170,
                summary=(
                    "The interval reaches left across 1 or more poles. Each minimum between 2 poles that lies below "
                    "the level adds 2 roots, so the interval can hold many roots."
                ),
            ),
        )

    def check_param_tuple_validity(self, n: float, m: float, d: float, width: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LogGammaFunctionParamConditions
        highest_index = len(EXTREMUM_LOCATIONS) - 1
        if not (min(n, m) >= 0.0 and max(n, m) <= highest_index and n == math.floor(n) and m == math.floor(m)):
            return ParamTupleValidity.new_invalid(conditions.N_AND_M_ARE_INTEGERS_IN_RANGE)
        elif not 0.0 < abs(d) < width:
            return ParamTupleValidity.new_invalid(conditions.ROOT_IS_INSIDE_INTERVAL)

        lower, upper = self.interval_bounds(n, m, d, width)
        if m > 0.0:
            # f is positive at the upper bound, because d < width, so f must be negative at the lower one
            if n == 0.0 and d > 0.0 and self.parametrized_fun(lower, 0.0, n, m, d, width) < 0.0:
                return ParamTupleValidity.new_valid()
            else:
                return ParamTupleValidity.new_invalid(conditions.INTERVAL_WITH_POLES_HOLDS_SIGN_CHANGE)
        elif -n < lower and (n == 0.0 or upper < 1.0 - n):
            return ParamTupleValidity.new_valid()
        else:
            return ParamTupleValidity.new_invalid(conditions.INTERVAL_HOLDS_M_POLES)

    test_cases = (
        FormulaTestCase.value(
            params={"n": 0.0, "m": 0.0, "d": 0.5, "width": 2.0}, x=EXTREMUM_LOCATIONS[0] + 0.5, c=0.0, expected=0.0
        ),
        # ln(Gamma(4)) - ln(Gamma(3)) = ln(3), with the root at 3 = e_0 + d
        FormulaTestCase.value(
            params={"n": 0.0, "m": 0.0, "d": 3.0 - EXTREMUM_LOCATIONS[0], "width": 4.0},
            x=4.0,
            c=0.0,
            expected=math.log(3.0),
            rtol=1e-15,
        ),
        # c = -1 shifts x, so x = 3 is u = 4
        FormulaTestCase.value(
            params={"n": 0.0, "m": 0.0, "d": 3.0 - EXTREMUM_LOCATIONS[0], "width": 4.0},
            x=3.0,
            c=-1.0,
            expected=math.log(3.0),
            rtol=1e-15,
        ),
        # c = 1 stretches x about the pole at 0 by the factor 3/4, so x = 16/3 is u = 4
        FormulaTestCase.value(
            params={"n": 0.0, "m": 0.0, "d": 3.0 - EXTREMUM_LOCATIONS[0], "width": 4.0},
            x=16.0 / 3.0,
            c=1.0,
            expected=math.log(3.0),
            rtol=1e-14,
        ),
        # with the root at -1/4 = e_1 + d, c = -1/4 stretches x about the pole at 0 by the factor 1/2, so x = -1 is
        # u = -1/2; Gamma(-1/2) = -2*sqrt(pi), and Gamma(-1/4) = -4.9016...
        FormulaTestCase.value(
            params={"n": 1.0, "m": 0.0, "d": -0.25 - EXTREMUM_LOCATIONS[1], "width": 0.375},
            x=-1.0,
            c=-0.25,
            expected=math.log(2.0 * math.sqrt(math.pi) / 4.901666809860711),
            rtol=1e-14,
        ),
        # the pole at 0 lies right of x, at a distance of 2^-60 + 2^-120; with the root at 4 = e_0 + d, Gamma(r) = 6
        FormulaTestCase.value(
            params={"n": 0.0, "m": 1.0, "d": 4.0 - EXTREMUM_LOCATIONS[0], "width": 6.0},
            x=0.0,
            c=0.0,
            expected=60.0 * math.log(2.0) - math.log(6.0),
            rtol=1e-15,
        ),
        FormulaTestCase.invalid(params={"n": 0.5, "m": 0.0, "d": 0.25, "width": 0.5}),
        FormulaTestCase.invalid(params={"n": 0.0, "m": 0.5, "d": 4.0, "width": 8.0}),
        FormulaTestCase.invalid(params={"n": -1.0, "m": 0.0, "d": 0.25, "width": 0.5}),
        FormulaTestCase.invalid(params={"n": 17.0, "m": 0.0, "d": 0.25, "width": 0.5}),
        FormulaTestCase.invalid(params={"n": 0.0, "m": 17.0, "d": 4.0, "width": 8.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "m": 0.0, "d": 0.0, "width": 0.5}),  # the root at the extremum
        FormulaTestCase.invalid(params={"n": 0.0, "m": 0.0, "d": 0.5, "width": 0.5}),  # the root on the far bound
        FormulaTestCase.invalid(params={"n": 0.0, "m": 0.0, "d": -0.5, "width": 1.5}),  # the pole at 0 inside
        FormulaTestCase.invalid(params={"n": 1.0, "m": 0.0, "d": 0.25, "width": 0.75}),  # the pole at 0 inside
        FormulaTestCase.invalid(params={"n": 1.0, "m": 1.0, "d": 0.25, "width": 0.4}),  # both n and m above 0
        FormulaTestCase.invalid(params={"n": 0.0, "m": 1.0, "d": -0.5, "width": 1.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "m": 1.0, "d": 1.0, "width": 4.0}),  # f is positive at both bounds
        FormulaTestCase.interval_bounds(
            params={"n": 2.0, "m": 0.0, "d": -0.125, "width": 0.25},
            expected=(EXTREMUM_LOCATIONS[2] - 0.25, EXTREMUM_LOCATIONS[2]),
        ),
        FormulaTestCase.interval_bounds(
            params={"n": 0.0, "m": 3.0, "d": 4.0, "width": 8.0},
            expected=(EXTREMUM_LOCATIONS[3], EXTREMUM_LOCATIONS[0] + 8.0),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LogGammaFunctionPresentation(FormulaPresentation, formula=LogGammaFunction):
    """This class declares what a reader sees of `LogGammaFunction`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"Picks an extremum $\xi_{\param{n}}$ of the gamma function: its minimum on $\x > 0$ for $\param{n} = "
                r"0$, and otherwise its extremum between the poles at $-\param{n}$ and $1 - \param{n}$."
            ),
        ),
        ParamPresentation(
            "m",
            latex_symbol="m",
            meaning=(
                r"The number of poles in the interval. If $\param{m} > 0$, the interval starts at the extremum "
                r"$\xi_{\param{m}}$, left of those poles."
            ),
        ),
        ParamPresentation(
            "d",
            latex_symbol="d",
            meaning=(
                r"The offset from the extremum $\xi_{\param{n}}$ to the root, at $\c = 0$. If the interval holds "
                "several roots, the offset is that of the rightmost one."
            ),
        ),
        ParamPresentation(
            "width",
            latex_symbol="h",
            meaning=r"How far the interval reaches from the extremum $\xi_{\param{n}}$.",
        ),
    )
    definitions = (
        (r"\tmp{\delta}", r"2^{-60} + 2^{-120}"),
        (r"\fn{F}(\x)", r"\ln\left(\left|\Gamma(\x - \tmp{\delta})\right|\right)"),
        (r"\tmp{r}", r"\xi_{\param{n}} + \param{d}"),
        (
            r"\tmp{u}",
            r"\begin{cases} \frac{\tmp{r} + \param{n}}{\tmp{r} + \param{n} + \c} (\x + \param{n}) - \param{n} & "
            r"\text{for}\: \c > 0 \\ 1 - \param{n} - \frac{1 - \param{n} - \tmp{r}}{1 - \param{n} - \tmp{r} - \c} "
            r"(1 - \param{n} - \x) & \text{for}\: \c < 0 \text{ and } \param{n} > 0 \\ \x - \c & \text{otherwise} "
            r"\end{cases}",
        ),
    )
    expression = r"\fn{F}(\tmp{u}) - \fn{F}(\tmp{r})"
    interval = (
        r"\begin{cases} [\xi_{\param{m}}, \xi_{\param{n}} + \param{width}] & \text{if } \param{m} > 0 \\ "
        r"[\xi_{\param{n}}, \xi_{\param{n}} + \param{width}] & \text{if } \param{m} = 0 \text{ and } \param{d} > 0 \\ "
        r"[\xi_{\param{n}} - \param{width}, \xi_{\param{n}}] & \text{otherwise} \end{cases}"
    )
    summary = (
        "The logarithm of the gamma function minus a level. It has 1 minimum between every 2 neighboring poles of the "
        "gamma function, and 1 right of the last pole, after which it grows a little faster than a line. The interval "
        "holds 1 root, or reaches across poles and holds more."
    )
    notes = (
        r"$\xi_{\param{n}}$ is the location of an extremum of $\Gamma$, and of a minimum of "
        r"$\ln\left(|\Gamma|\right)$: $\xi_0 = 1.4616$, the minimum on $\x > 0$, and $\xi_1 = -0.5041$, $\xi_2 = "
        r"-1.5735$, $\xi_3 = -2.6107$ and so on, 1 between each 2 poles.",
        root_moves_by_c_note(r"\tmp{r}"),
        r"Where a shift by $\c$ would move a neighboring pole toward the root, $\x$ is stretched about that pole "
        r"instead. $\ln\left(|\Gamma|\right)$ rises to infinity on both sides of a pole, so a pole that enters the "
        r"interval would add roots without changing the signs at the bounds.",
        r"$\tmp{\delta}$ moves the poles of $f$, so that no float lies on a pole and $f$ is finite at every $\x$.",
        r"The 2 logarithms are computed and subtracted with about 75 bits, so that $f$ keeps full precision next to a "
        r"root close to an extremum.",
    )
    effect_of_c = OtherEffectOfC(
        sentence=(
            "Shifts the function along the x-axis, or stretches it about a pole next to the root when the shift would "
            "move that pole toward the root."
        )
    )
