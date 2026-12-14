"""This formula is the gamma function minus its value at the root, with the root next to an extremum of the function."""

import math

from sunnbear._core.problems.catalog.c02_standard_function_families.formula_helpers import (
    offset_from_root,
    offset_from_root_note,
)
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import gamma_function_difference

# `EXTREMUM_LOCATIONS[n]` is the float64 nearest to the location of an extremum of the gamma function: at n = 0 its
# minimum on x > 0, and for n >= 1 its extremum between the poles at -n and 1 - n. Each is the zero of the digamma
# function psi = Gamma'/Gamma on that range, which mpmath's `findroot` of `digamma` gave at 40 digits.
EXTREMUM_LOCATIONS = (
    1.4616321449683622,
    -0.5040830082644554,
    -1.5734984731623904,
    -2.6107208684441447,
    -3.635293366436901,
    -4.653237761743142,
    -5.6671624415568855,
    -6.678418213073427,
    -7.687788325031626,
    -8.695764163816401,
    -9.702672540001863,
    -10.708740838254144,
    -11.714133061228955,
    -12.718971025749207,
    -13.723347457363827,
    -14.727334416018529,
    -15.730988906332882,
)
# Above `_LARGEST_UPPER_BOUND`, a value of Gamma at the upper bound would overflow float64.
_LARGEST_UPPER_BOUND = 171.0


class GammaFunction(Formula):
    """`GammaFunction` is ``Gamma(x - c) - Gamma(e_n + d)``, on an interval that has the extremum ``e_n`` as 1 bound.

    The gamma function has a minimum of 0.8856 at ``e_0 = 1.4616`` on ``x > 0``, rises as ``1/x`` toward its pole at 0
    and faster than any exponential for a large ``x``. On ``x < 0`` it has a pole at each integer, and 1 extremum
    ``e_n`` between the poles at ``-n`` and ``1 - n``, whose magnitude shrinks about as ``1/n!``.

    - ``n`` picks the extremum ``e_n``, from `EXTREMUM_LOCATIONS`.
    - ``d`` is the root's offset from the extremum, at ``c = 0``, on either side of it. A small ``|d|`` puts the root
      next to the flat extremum, where the root and its mirror image across the extremum come close to a double root.
    - ``width`` is the width of the interval, which runs from the extremum to ``e_n + width`` for ``d > 0``, and to
      ``e_n - width`` for ``d < 0``. A larger ``width`` takes the far bound further toward a pole, where the function
      rises as ``1/(x - pole)``, or toward a large ``x``, where it grows faster than any exponential.

    A tuple is valid only when the interval holds the root and no pole, and its upper bound is at most 171, where
    ``Gamma`` is still finite.

    ``c`` shifts x, so the root lies at ``x = e_n + d + c``.

    The formula computes ``Gamma(r + u) - Gamma(r)`` with `gamma_function_difference`, where ``r = e_n + d`` and
    ``u = x - c - r``; `gamma_function_difference` adds ``r`` and ``u`` and subtracts the 2 values of ``Gamma`` as
    double-doubles: next to a root close to an extremum, the 2 values nearly cancel.

    ``u`` comes from `offset_from_root`, which keeps ``u`` nonzero on every float of x next to the root; computed as
    ``(x - c) - r``, ``u`` would be 0 on several of them, because ``x - c`` is rounded first.

    References:
        - NIST Digital Library of Mathematical Functions, §5.2, for the definition, and §5.4(iii) for the minimum on
          ``x > 0``. https://dlmf.nist.gov/5.2
    """

    number = (2, 12, 2, 1)
    name = "Gamma function"
    param_names = ("n", "d", "width")

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, d: float, width: float) -> float:
        """Evaluate ``Gamma(r + u) - Gamma(r)`` at ``r = e_n + d`` and ``u = x - c - r``."""
        r = EXTREMUM_LOCATIONS[int(n)] + d
        return gamma_function_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, n: float, d: float, width: float) -> tuple[float, float]:
        """Return ``[e_n, e_n + width]`` for ``d > 0``, and ``[e_n - width, e_n]`` for ``d < 0``."""
        extremum = EXTREMUM_LOCATIONS[int(n)]
        if d > 0.0:
            return (extremum, extremum + width)
        else:
            return (extremum - width, extremum)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 4 recipes: on both sides of the minimum on ``x > 0``, and on both sides of the extrema on ``x < 0``.

        Each recipe sweeps ``|d|`` from 2^-20, where the root lies next to the extremum, up to close to the far bound.
        Below 2^-20, the c-range, about ``±d``, is narrower than validation accepts: a shift by more than ``|d|`` moves
        the root, or its mirror image across the extremum, onto the interval's bound at the extremum.

        - Right of the minimum: ``width`` from 2^-1 to 2^7, so that the function on the interval ranges from close to
          a parabola, at the smallest width, to dominated by its faster-than-exponential growth, at the largest.
        - Left of the minimum: ``width`` from 0.2 to 1.4; at 1.4, the lower bound lies 0.06 from the pole at 0.
        - The extrema on ``x < 0``: ``n`` at the powers of 2 from 1 to 16, with ``width`` up to 0.5 toward the pole at
          ``1 - n``, and up to 0.25 toward the pole at ``-n``, which lies closer to the extremum. Apart from its scale,
          about ``1/n!``, the function on the interval changes little with ``n``.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, 6.0, 2.0, ParamNotation.POW2),
                    ParamAxis("width", -1.0, 7.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    r"Right of the minimum: $\param{d}$ from $2^{-20}$ to $2^6$, and $\param{width}$ from $2^{-1}$ "
                    r"to $2^7$."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 0.0, 1.0),
                    ParamAxis("d", -20.0, 0.0, 2.0, ParamNotation.NEG_POW2),
                    ParamAxis("width", 0.2, 1.4, 0.4),
                ),
                summary=(
                    r"Left of the minimum: $\param{d}$ from $-2^{-20}$ to $-1$, and $\param{width}$ from 0.2 to 1.4."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -20.0, -2.0, 3.0, ParamNotation.POW2),
                    ParamAxis("width", 0.2, 0.5, 0.15),
                ),
                summary=(
                    r"Right of the extrema on $\x < 0$: $\param{n}$ from 1 to 16, $\param{d}$ from $2^{-20}$ to "
                    r"$2^{-2}$, and $\param{width}$ from 0.2 to 0.5."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("n", 0.0, 4.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d", -20.0, -2.0, 3.0, ParamNotation.NEG_POW2),
                    ParamAxis("width", 0.2, 0.25, 0.05),
                ),
                summary=(
                    r"Left of the extrema on $\x < 0$: $\param{n}$ from 1 to 16, $\param{d}$ from $-2^{-2}$ to "
                    r"$-2^{-20}$, and $\param{width}$ from 0.2 to 0.25."
                ),
            ),
        )

    def is_param_tuple_valid(self, n: float, d: float, width: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not (n == round(n) and 0 <= n < len(EXTREMUM_LOCATIONS) and 0.0 < abs(d) < width):
            return False
        else:
            lower, upper = self.interval_bounds(n, d, width)
            if n == 0.0:
                return lower > 0.0 and upper <= _LARGEST_UPPER_BOUND
            else:
                return -n < lower and upper < 1.0 - n

    test_cases = (
        FormulaTestCase.value(
            params={"n": 0.0, "d": 0.5, "width": 2.0}, x=EXTREMUM_LOCATIONS[0] + 0.5, c=0.0, expected=0.0
        ),
        # Gamma(3) - Gamma(2) = 1, with the root at 2 = e_0 + d
        FormulaTestCase.value(
            params={"n": 0.0, "d": 2.0 - EXTREMUM_LOCATIONS[0], "width": 2.0}, x=3.25, c=0.25, expected=1.0, rtol=1e-15
        ),
        # Gamma(-1/2) - Gamma(-3/4), with the root at -3/4 = e_1 + d, and Gamma(-1/2) = -2*sqrt(pi)
        FormulaTestCase.value(
            params={"n": 1.0, "d": -0.75 - EXTREMUM_LOCATIONS[1], "width": 0.375},
            x=-0.5,
            c=0.0,
            expected=-2.0 * math.sqrt(math.pi) - math.gamma(-0.75),
            rtol=1e-14,
        ),
        FormulaTestCase.invalid(params={"n": 0.0, "d": 0.5, "width": 0.5}),  # the root on the far bound
        FormulaTestCase.invalid(params={"n": 0.0, "d": 0.0, "width": 0.5}),
        FormulaTestCase.invalid(params={"n": 0.0, "d": -0.5, "width": 1.5}),  # the pole at 0 inside the interval
        FormulaTestCase.invalid(params={"n": 0.0, "d": 1.0, "width": 175.0}),  # Gamma overflows at the upper bound
        FormulaTestCase.invalid(params={"n": 1.0, "d": 0.25, "width": 0.75}),  # the pole at 0 inside the interval
        FormulaTestCase.invalid(params={"n": 1.5, "d": 0.25, "width": 0.25}),
        FormulaTestCase.interval_bounds(
            params={"n": 2.0, "d": -0.125, "width": 0.25},
            expected=(EXTREMUM_LOCATIONS[2] - 0.25, EXTREMUM_LOCATIONS[2]),
        ),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GammaFunctionPresentation(FormulaPresentation, formula=GammaFunction):
    """This class declares what a reader sees of `GammaFunction`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The extremum $\xi_{\param{n}}$ of $\Gamma$ at 1 bound of the interval: its minimum on $\x > 0$ for "
                r"$\param{n} = 0$, and otherwise its extremum between the poles at $-\param{n}$ and $1 - \param{n}$."
            ),
        ),
        ParamPresentation("d", latex_symbol="d", meaning=r"The root's offset from the extremum, at $\c = 0$."),
        ParamPresentation("width", latex_symbol="h", meaning="The width of the interval."),
    )
    definitions = (
        (r"\tmp{r}", r"\xi_{\param{n}} + \param{d}"),
        (r"\tmp{u}", r"\x - \c - \tmp{r}"),
    )
    expression = r"\Gamma(\tmp{r} + \tmp{u}) - \Gamma(\tmp{r})"
    interval = (
        r"\begin{cases} [\xi_{\param{n}}, \xi_{\param{n}} + \param{width}] & \text{if } \param{d} > 0 \\ "
        r"[\xi_{\param{n}} - \param{width}, \xi_{\param{n}}] & \text{otherwise} \end{cases}"
    )
    summary = (
        "The gamma function minus a level, with 1 root, on an interval that runs from an extremum of the gamma "
        "function either toward a large x, where it grows as the factorial, or toward a pole; next to the flat "
        "extremum, the root and its mirror image across it come close to a double root."
    )
    notes = (
        r"$\xi_{\param{n}}$ is the location of an extremum of $\Gamma$, a zero of the digamma function "
        r"$\psi = \Gamma' / \Gamma$: $\xi_0 = 1.4616$, the minimum on $\x > 0$, and $\xi_1 = -0.5041$, "
        r"$\xi_2 = -1.5735$, $\xi_3 = -2.6107$ and so on, 1 between each 2 poles.",
        offset_from_root_note(r"\tmp{r}"),
        r"The formula adds $\tmp{r}$ and $\tmp{u}$ with about 106 bits, and subtracts the 2 values of $\Gamma$ with "
        r"about 75, so that it keeps full precision next to a root close to an extremum.",
    )
    param_conditions = (
        r"$\param{n}$ is an integer from 0 to 16",
        r"$0 < |\param{d}| < \param{width}$",
        r"the interval holds no pole of $\Gamma$, and its upper bound is at most 171",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
