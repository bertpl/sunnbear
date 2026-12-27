"""This formula is the derivative of the Airy function Bi, or that derivative minus its value at the root."""

from sunnbear._core.problems.catalog.presentation_notes import every_root_moves_by_c_note, offset_from_root_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    airy_bi_and_derivative,
    airy_bi_derivative_difference,
    airy_bi_zero,
    offset_from_root,
)

from .parameter_limits import HIGHEST_X, is_valid_n_roots


class DerivativeOfTheAiryFunctionBi(Formula):
    """`DerivativeOfTheAiryFunctionBi` is ``Bi'(x - c) - Bi'(r)``, or ``Bi'(x - c)`` for ``r = 0``, on ``[xi_n, b]``.

    For ``x < 0``, ``Bi'`` has waves that get slowly higher and closer together to the left, with its first root at
    ``x = -2.2944``. Its last trough is 0.4483, at ``x = 0``, and right of it, ``Bi'`` grows faster than an exponential.

    - ``n`` is the number of roots of ``Bi'`` in the interval. For ``n > 0``, the lower bound ``xi_n`` is the crest or
      trough just left of the ``n``-th of them, counted from the right. It is the ``(n + 1)``-th zero of ``Bi``, because
      ``Bi'' = x*Bi``, and the first zero of ``Bi`` lies right of all roots of ``Bi'``. For ``n = 0``, the lower bound
      is ``xi_0 = 0``.
    - ``r`` is the location of the rightmost root at ``c = 0``, which sets the level ``Bi'(r)``. For ``r = 0``, the
      formula subtracts no level.
    - ``b`` is the upper bound.

    A tuple is valid only when the function has opposite signs at both bounds. ``Bi'`` is positive at the upper bound,
    and above the level there for ``r < b``. So ``n`` is odd, which makes the lower bound a trough below 0, or ``n`` is
    0 and ``r > 0``.

    ``b`` is at most 64. Some solvers square the function's values, and further right these values are so large that the
    squares would overflow.

    ``c`` shifts x, so every root moves by ``c``.

    For ``r > 0``, the formula computes the difference with `airy_bi_derivative_difference`. Next to ``r``, that
    function sums the Taylor series of ``Bi'`` about ``r``, so that the difference does not cancel.

    References:
        - NIST Digital Library of Mathematical Functions, §9.2 for the definition of ``Bi``, and §9.9 for the zeros of
          ``Bi`` and ``Bi'``. https://dlmf.nist.gov/9.2
    """

    number = (2, 7, 5, 4)
    name = "Derivative of the Airy function Bi"
    stable_id = "tpsqp0rp"
    param_names = ("n", "r", "b")

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, r: float, b: float) -> float:
        """Evaluate ``Bi'(x - c)`` for ``r = 0``, else ``Bi'(x - c) - Bi'(r)``."""
        if r == 0.0:
            return airy_bi_and_derivative(x - c)[1]
        else:
            return airy_bi_derivative_difference(x - c, r, offset_from_root(x, c, r))

    def interval_bounds(self, n: float, r: float, b: float) -> tuple[float, float]:
        """Return the interval ``[xi_n, b]``."""
        if n == 0.0:
            return (0.0, b)
        else:
            return (airy_bi_zero(n + 1.0), b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 5 recipes: the first root, many roots, and a level at the trough, on the growth, and across the waves.

        - The first root: ``n = 1`` and ``r = 0``, with ``b`` from 1/4 to 64.
        - Many roots: ``r = 0``, with ``n`` from 1 to 2^30 and the same ``b``.
        - A level next to the trough: ``n = 0``, with ``r`` from 2^-20 to 1/2, and ``b`` from 1 to 64.
        - A level on the growth: ``n = 0``, with ``r`` from 1 to 60, and ``b`` from 2 to 64.
        - A level that the far waves reach: ``n`` from 1 to 2^20 and ``r`` from 1/4 to 4, with ``b`` from 4 to 64.
        """
        no_level_axis = ParamAxis("r", 0.0, 0.0, 1.0)
        no_waves_axis = ParamAxis("n", 0.0, 0.0, 1.0)
        b_from_quarter_axis = ParamAxis("b", -2.0, 6.0, 0.25, ParamNotation.POW2)
        return (
            ParamProductGrid(
                axes=(ParamAxis("n", 1.0, 1.0, 1.0), no_level_axis, b_from_quarter_axis),
                summary=(
                    "The interval holds only the first root. Test problems get harder as it reaches further up the "
                    "growth, which is faster than any exponential."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 30.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    no_level_axis,
                    b_from_quarter_axis,
                ),
                n_tuples=90,
                summary=(
                    "The interval holds many roots, on waves that get closer together to the left. More roots are "
                    "harder."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    no_waves_axis,
                    ParamAxis("r", -20.0, -1.0, 0.5, ParamNotation.POW2),
                    ParamAxis("b", 0.0, 6.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=70,
                summary=(
                    "The level lies just above a trough, so the root lies next to a smooth minimum, and the function "
                    "then grows faster than any exponential."
                ),
            ),
            ParamSubsetGrid(
                axes=(no_waves_axis, ParamAxis("r", 1.0, 60.0, 1.0), ParamAxis("b", 2.0, 64.0, 2.0)),
                n_tuples=150,
                summary=(
                    "The root lies on the growth, up to where the function is extremely large. The further up, the "
                    "harder the test problems."
                ),
            ),
            ParamSubsetGrid(
                axes=(
                    ParamAxis("n", 1.0, 20.0, 0.5, ParamNotation.POW2, ParamRounding.NEAREST_ODD_INTEGER),
                    ParamAxis("r", 0.25, 4.0, 0.25),
                    ParamAxis("b", 2.0, 6.0, 0.25, ParamNotation.POW2),
                ),
                n_tuples=110,
                summary=(
                    "The level lies on the growth, and the interval also holds from a few to very many waves on the "
                    "left. They get higher to the left, so some of them may reach the level."
                ),
            ),
        )

    def is_param_tuple_valid(self, n: float, r: float, b: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        if not is_valid_n_roots(n) or not 0.0 <= r < b <= HIGHEST_X:
            return False
        elif n == 0.0:
            return r > 0.0
        else:
            return n % 2.0 == 1.0

    # the expected values other than 0 are mpmath's, at 40 digits
    test_cases = (
        FormulaTestCase.value(params={"n": 1.0, "r": 0.0, "b": 4.0}, x=0.0, c=0.0, expected=0.4482883573538264),
        FormulaTestCase.value(params={"n": 1.0, "r": 0.0, "b": 4.0}, x=1.5, c=0.5, expected=0.9324359333927756),
        FormulaTestCase.value(params={"n": 0.0, "r": 2.0, "b": 4.0}, x=2.0, c=0.0, expected=0.0),
        # Bi'(3) - Bi'(2)
        FormulaTestCase.value(params={"n": 0.0, "r": 2.0, "b": 4.0}, x=2.5, c=-0.5, expected=18.82153291644928),
        # Bi'(1) - Bi'(2)
        FormulaTestCase.value(params={"n": 0.0, "r": 2.0, "b": 4.0}, x=1.0, c=0.0, expected=-3.1682461165401143),
        FormulaTestCase.invalid(params={"n": -1.0, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 2.0**31 + 1.0, "r": 0.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "r": 0.0, "b": 4.0}),  # no root
        FormulaTestCase.invalid(params={"n": 2.0, "r": 0.0, "b": 4.0}),  # f is positive at both bounds
        FormulaTestCase.invalid(params={"n": 1.0, "r": 0.0, "b": 0.0}),  # the upper bound is not above 0
        FormulaTestCase.invalid(params={"n": 0.0, "r": -1.0, "b": 4.0}),
        FormulaTestCase.invalid(params={"n": 0.0, "r": 4.0, "b": 4.0}),  # the root on the upper bound
        FormulaTestCase.invalid(params={"n": 0.0, "r": 4.0, "b": 65.0}),  # f is too large at the upper bound
        FormulaTestCase.interval_bounds(params={"n": 0.0, "r": 2.0, "b": 4.0}, expected=(0.0, 4.0)),
        FormulaTestCase.interval_bounds(params={"n": 3.0, "r": 0.0, "b": 4.0}, expected=(-6.169852128310251, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DerivativeOfTheAiryFunctionBiPresentation(FormulaPresentation, formula=DerivativeOfTheAiryFunctionBi):
    """This class declares what a reader sees of `DerivativeOfTheAiryFunctionBi`."""

    param_presentations = (
        ParamPresentation(
            "n",
            latex_symbol="n",
            meaning=(
                r"The number of roots of $\operatorname{Bi'}$ in the interval. If $\param{n} = 0$, the interval starts "
                r"at the last trough, at $\x = 0$."
            ),
        ),
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=(
                r"The location of the rightmost root at $\c = 0$, which sets the level. If $\param{r} = 0$, there is "
                r"no level, and the roots are those of $\operatorname{Bi'}$."
            ),
        ),
        ParamPresentation("b", latex_symbol="b", meaning="The upper bound of the interval."),
    )
    expression = (
        r"\begin{cases} \operatorname{Bi'}(\x - \c) & \text{if } \param{r} = 0 \\ "
        r"\operatorname{Bi'}(\x - \c) - \operatorname{Bi'}(\param{r}) & \text{otherwise} \end{cases}"
    )
    interval = r"[\xi_{\param{n}}, \param{b}]"
    summary = (
        "The derivative of the Airy function Bi, with or without a level. To the left, its waves get slowly higher, "
        "and lie closer and closer together. To the right, it grows faster than any exponential. The interval holds "
        "from 1 to very many roots."
    )
    notes = (
        r"$\operatorname{Bi}$ is a solution of $y'' = \x y$, so $\operatorname{Bi'}$ has a crest or a trough at every "
        r"zero of $\operatorname{Bi}$ and at 0. The last trough, at 0, is 0.4483 high, so $\operatorname{Bi'}$ has no "
        r"root next to it.",
        r"$\xi_{\param{n}}$ is the crest or trough just left of the $\param{n}$-th root of $\operatorname{Bi'}$, "
        r"counted from the right: $\xi_1 = -3.2711$, $\xi_2 = -4.8307$, $\xi_3 = -6.1699$ and so on. $\xi_0 = 0$ is "
        r"the last trough.",
        every_root_moves_by_c_note(),
        offset_from_root_note(r"\param{r}", root_name="the rightmost root"),
        r"For $\param{r} > 0$, the formula sums the Taylor series of $\operatorname{Bi'}$ about $\param{r}$ next to "
        r"the rightmost root, so that it keeps full precision there.",
    )
    param_conditions = (
        r"$\param{n}$ is an integer from 0 to $2^{31}$, so that the interval lies far right of $-10^{10}$: further "
        r"left, neighboring floats lie too far apart to resolve the waves",
        r"$\param{n}$ is odd, or $\param{n} = 0$ and $\param{r} > 0$, so that $f$ is negative at the lower bound",
        r"$0 \le \param{r} < \param{b}$, so that $f$ is positive at the upper bound",
        r"$\param{b} \le 64$, because some solvers square the function's values, which are about $3 \cdot 10^{148}$ at "
        r"64 and even larger further right",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
