"""This formula is Minkowski's question-mark function minus a level, with a tiny linear term at a dyadic level."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.floats import TINY_LINEAR_TERM_SLOPE


class MinkowskiQuestionMarkFunction(Formula):
    """`MinkowskiQuestionMarkFunction` is ``?(u) - d + eps*(u - ?^-1(d))`` on ``[0, 1]``, with ``u = x - c``.

    For ``u = [a0; a1, a2, …]``, a continued fraction, Minkowski's question-mark function is
    ``?(u) = a0 + 2*sum(k >= 1) (-1)^(k+1)*2^(-(a1 + … + ak))``. It is continuous and strictly increasing, with a
    derivative of 0 almost everywhere. ``?`` maps the rationals onto the dyadic rationals, as in ``?(1/3) = 1/4`` and
    ``?(1/(k + 1)) = 2^-k``, and the quadratic irrationals onto the rationals that are not dyadic, as in
    ``?((sqrt(5) - 1)/2) = 2/3``.

    At a rational, ``?`` approaches its value faster than any power of the distance. ``?(1 - u) = 1 - ?(u)``.

    ``?`` maps ``[0, 1]`` onto ``[0, 1]``, so f rises from about ``-d`` to about ``1 - d`` on the interval. Beyond it,
    ``?(u + 1) = ?(u) + 1``, so f stays increasing when ``c`` shifts it.

    - ``d`` is the level, at most 1/2, because ``d`` and ``1 - d`` give mirror images of each other. ``d`` is at least
      ``?(2^-9) = 2^-511``, so that the root ``?^-1(d)`` lies at or above ``2^-9``, where the formula computes the
      continued fraction of ``u`` exactly.
    - ``eps`` is 0 or `TINY_LINEAR_TERM_SLOPE`, the slope of the tiny linear term.

    ``c`` shifts x by ``c`` itself.

    Exact zeros of f are avoided in 2 ways:

    - **a sum from ``-d``:** ``?(u) - d`` is summed from ``-d`` on, so where the leading terms of ``?(u)`` add up to
      ``d``, they cancel it exactly, and f is the sum of the terms after them;
    - **the tiny linear term at a dyadic level:** at a dyadic level, the root ``?^-1(d)`` is rational, and even that
      sum underflows to 0 within about ``1/(1074*q^2)`` of a root with denominator ``q``. The tiny linear term,
      anchored at the root, keeps f from 0 there.

    The recipes set ``eps`` only at dyadic levels; at the others, f is not 0 next to the root, down to the distance
    that bisection's 40 halvings of the interval resolve.

    References:
        - Salem, R. (1943). On some singular monotonic functions which are strictly increasing. Transactions of the
          American Mathematical Society 53(3), 427-439. Its section 4 gives the sum over the partial quotients, formula
          (11), which ``parametrized_fun`` evaluates, and shows that ``?`` is strictly increasing and singular, and
          that it maps the rationals onto the dyadic rationals and the quadratic irrationals onto the other rationals.
          https://doi.org/10.1090/S0002-9947-1943-0007929-6
    """

    number = (2, 8, 5)
    name = "Minkowski question-mark function"
    param_names = ("d", "eps")

    @staticmethod
    def parametrized_fun(x: float, c: float, d: float, eps: float) -> float:
        """Evaluate ``?(u) - d + eps*(u - ?^-1(d))`` at ``u = x - c``.

        The continued fraction of the fractional part ``t`` of ``abs(u)`` is exact at or above ``2^-9``, by Euclid's
        algorithm on ``t*2^62`` and ``2^62`` in int64.

        Below ``2^-9``, ``?(t) = 2^(1 - a1)*(1 - ?(r)/2)``, with ``a1 + r = 1/t``, is below ``2^-511``, the smallest
        level. There the formula replaces ``?(r)`` by ``r``, which keeps f continuous and increasing; the root lies at
        or above ``2^-9``, so the replacement never moves the root.

        The root ``?^-1(d)`` is computed only where ``eps`` is not 0.
        """
        u = x - c
        # For u >= 0 the sum starts at -d, so that leading terms that add up to a dyadic d cancel it exactly. For u < 0,
        # ?(u) = -?(-u): the sum of ?(-u) starts at 0, and d is subtracted after the negation, because a sum that
        # started at -d would turn into +d.
        is_negative = u < 0.0
        whole = float(math.floor(abs(u)))
        t = abs(u) - whole
        total = 0.0 if is_negative else -d
        if t >= 2.0**-9:
            # t*2^62 is an integer below 2^62, so each partial quotient of t = numerator/denominator is exact
            numerator = int(t * 2.0**62)
            denominator = 2**62
            exponent_sum = 0
            sign = 1.0
            # once exponent_sum reaches 1100, the terms have underflowed to 0
            while numerator != 0 and exponent_sum < 1100:
                partial_quotient = denominator // numerator
                denominator, numerator = numerator, denominator - partial_quotient * numerator
                exponent_sum += partial_quotient
                total += sign * 2.0 ** (1 - exponent_sum)
                sign = -sign
        elif t > 0.0:
            # below 2^-9, ?(r) is replaced by r in ?(t) = 2^(1 - a1)*(1 - ?(r)/2), as the docstring says
            inverse = 1.0 / t
            a1 = float(math.floor(inverse))
            total += 2.0 ** (1.0 - a1) * (1.0 - 0.5 * (inverse - a1))
        if is_negative:
            total = -(total + whole) - d
        else:
            total = total + whole
        if eps == 0.0:
            return total
        else:
            # --- the root ?^-1(d) ---------------
            # d = digits/2^n_digits with an odd integer digits; doubling a float is exact
            scaled_d = d
            n_digits = 0
            while scaled_d != math.floor(scaled_d):
                scaled_d *= 2.0
                n_digits += 1
            digits = int(scaled_d)
            # Conway's box function: after d's leading 0s, the lengths of the runs of equal binary digits of d are the
            # partial quotients of the root from the 2nd on, and the 1st is the number of leading 0s plus 1. The
            # continued fraction is evaluated from its last partial quotient, so the runs are read from d's last
            # digit, a 1, to its first; tail is the continued fraction [0; a_k, a_(k+1), …] of the runs read so far.
            tail = 0.0
            run_length = 0
            run_digit = 1
            while digits > 0:
                if digits & 1 == run_digit:
                    run_length += 1
                else:
                    tail = 1.0 / (run_length + tail)
                    run_length = 1
                    run_digit = 1 - run_digit
                digits >>= 1
                n_digits -= 1
            tail = 1.0 / (run_length + tail)  # the last run read is the run of 1s that starts at d's first 1
            root = 1.0 / (n_digits + 1 + tail)  # n_digits now counts d's leading 0s
            return total + eps * (u - root)

    def interval_bounds(self, d: float, eps: float) -> tuple[float, float]:
        """Return the interval ``[0, 1]``."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 2 that sweep ``d`` at ``eps = 0``, and 1 that sweeps the dyadic levels at ``eps = 2^-918``.

        - The sweep of ``d`` from 10^-20 to 10^-0.4, the largest value of the grid below 1/2, in steps of 0.1 in log10.
          A small level puts the root near 0, where ``?(u)`` is close to ``2^(1 - 1/u)``, a function as flat as
          ``exp(-1/u)``.
        - The sweep of ``d`` from 10^-150 to 10^-25 in steps of 2.5 in log10: below 10^-20, the core solver configs'
          evaluation counts change little from 1 decade of ``d`` to the next, so the step is coarser. The sweep starts
          at 10^-150, which keeps the root above ``2^-9``.
        - The sweep of the dyadic levels ``2^-k``, for ``k`` from 1 to 60, whose roots are the rationals ``1/(k + 1)``,
          at ``eps = 2^-918``, the 1 recipe with both a level and the tiny linear term: without a level, the only root
          of the function would lie at the lower bound.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("d", -20.0, -0.4, 0.1, ParamNotation.POW10), ParamAxis("eps", 0.0, 0.0, 1.0)),
                summary=r"The sweep of $\param{d}$ from $10^{-20}$ to $10^{-0.4}$ at $\param{eps} = 0$.",
            ),
            ParamProductGrid(
                axes=(ParamAxis("d", -150.0, -25.0, 2.5, ParamNotation.POW10), ParamAxis("eps", 0.0, 0.0, 1.0)),
                summary=r"The sweep of $\param{d}$ from $10^{-150}$ to $10^{-25}$ at $\param{eps} = 0$.",
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("d", -60.0, -1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("eps", -918.0, -918.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    r"The sweep of the dyadic levels $\param{d} = 2^{-k}$, for $k$ from 1 to 60, whose roots lie at "
                    r"$\x = \c + \frac{1}{k + 1}$, at $\param{eps} = 2^{-918}$."
                ),
            ),
        )

    def is_param_tuple_valid(self, d: float, eps: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return 2.0**-511 <= d <= 0.5 and eps in (0.0, TINY_LINEAR_TERM_SLOPE)

    test_cases = (
        FormulaTestCase.value(params={"d": 0.1, "eps": 0.0}, x=1.0 / 3.0, c=0.0, expected=0.25 - 0.1),  # ?(1/3)
        FormulaTestCase.value(params={"d": 0.1, "eps": 0.0}, x=2.0 / 3.0, c=0.0, expected=0.75 - 0.1),  # ?(2/3)
        # ?(1/phi) = 2/3, from the partial quotients 1, 1, 1, …; the float nearest to 1/phi moves it by about 1e-12
        FormulaTestCase.value(
            params={"d": 0.1, "eps": 0.0}, x=0.5 * (math.sqrt(5.0) - 1.0), c=0.0, expected=2.0 / 3.0 - 0.1, atol=1e-11
        ),
        FormulaTestCase.value(params={"d": 0.1, "eps": 0.0}, x=0.001, c=0.0, expected=-0.1),  # ?(1/1000) = 2^-999
        FormulaTestCase.value(params={"d": 0.1, "eps": 0.0}, x=1.0, c=0.0, expected=0.9),
        FormulaTestCase.value(params={"d": 0.1, "eps": 0.0}, x=0.0, c=0.25, expected=-0.125 - 0.1),  # ?(-1/4)
        FormulaTestCase.value(params={"d": 0.1, "eps": 0.0}, x=1.0, c=-0.25, expected=1.125 - 0.1),  # ?(5/4)
        # the root of 5/16 = 0.0101 in binary is [0; 2, 1, 1, 1] = 3/8, so f is 0 there
        FormulaTestCase.value(
            params={"d": 0.3125, "eps": TINY_LINEAR_TERM_SLOPE}, x=0.375, c=0.0, expected=0.0, atol=0.0
        ),
        FormulaTestCase.value(params={"d": 0.25, "eps": TINY_LINEAR_TERM_SLOPE}, x=0.5, c=0.0, expected=0.25),
        FormulaTestCase.invalid(params={"d": 0.0, "eps": 0.0}),
        FormulaTestCase.invalid(params={"d": 2.0**-512, "eps": 0.0}),  # the root would lie below 2^-9
        FormulaTestCase.invalid(params={"d": 0.6, "eps": 0.0}),
        FormulaTestCase.invalid(params={"d": 0.25, "eps": 1e-3}),
        FormulaTestCase.interval_bounds(params={"d": 0.1, "eps": 0.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class MinkowskiQuestionMarkFunctionPresentation(FormulaPresentation, formula=MinkowskiQuestionMarkFunction):
    """This class declares what a reader sees of `MinkowskiQuestionMarkFunction`."""

    param_presentations = (
        ParamPresentation("d", latex_symbol="d", meaning=r"The level, which $\fn{?}$ takes at the root."),
        ParamPresentation(
            "eps",
            latex_symbol=r"\varepsilon",
            meaning=r"The slope of the tiny linear term, 0 or $2^{-918}$.",
        ),
    )
    definitions = (
        (
            r"\fn{?}(\x)",
            (
                r"m_0 + 2 \sum_{k \ge 1} (-1)^{k + 1} 2^{-(m_1 + \cdots + m_k)} "
                r"\text{ with } \x = [m_0; m_1, m_2, \ldots]"
            ),
        ),
        (r"\tmp{u}", r"\x - \c"),
    )
    expression = r"\fn{?}(\tmp{u}) - \param{d} + \param{eps} (\tmp{u} - \fn{?}^{-1}(\param{d}))"
    interval = "[0, 1]"
    summary = (
        r"Minkowski's question-mark function minus a level: increasing, with a derivative of 0 almost everywhere "
        r"and flat next to every rational value of $\tmp{u}$, with 1 root."
    )
    notes = (
        (
            r"At a dyadic level $\param{d}$, the root is the rational $\fn{?}^{-1}(\param{d})$, where $\fn{?}$ "
            r"approaches $\param{d}$ faster than any power, so float64 rounds $f$ to 0 near the root; the tiny "
            r"linear term $\param{eps} (\tmp{u} - \fn{?}^{-1}(\param{d}))$ keeps $f$ from 0 there. At the other "
            r"levels, $f$ is not 0 near the root at bisection's resolution, and $\param{eps}$ is 0."
        ),
        (
            r"Near 0, $\fn{?}(\x)$ is close to $2^{1 - 1/\x}$, a function as flat as $e^{-1/\x}$, so a small "
            r"level puts the root where $f$ is extremely flat."
        ),
        (
            r"$\fn{?}$ maps the quadratic irrationals onto the rationals that are not dyadic, such as "
            r"$\fn{?}\left(\frac{\sqrt{5} - 1}{2}\right) = \frac{2}{3}$."
        ),
    )
    param_conditions = (
        (
            r"$2^{-511} \le \param{d} \le \frac{1}{2}$, so that the root $\fn{?}^{-1}(\param{d})$ is at least "
            r"$2^{-9}$"
        ),
        r"$\param{eps}$ is 0 or $2^{-918}$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
