"""This formula is the Riemann zeta function minus its value at the root, ``zeta(x - c) - zeta(r)``."""

import math

from sunnbear._core.problems.catalog.presentation_notes import offset_from_root_note, root_moves_by_c_note
from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import (
    HIGHEST_ABS_FUNCTION_VALUE,
    gamma_function,
    offset_from_root,
    riemann_zeta_difference,
)


class RiemannZetaFunction(Formula):
    """`RiemannZetaFunction` is ``zeta(x - c) - zeta(r)`` on the interval ``[r - d1, r + d2]``.

    On the real line, ``zeta`` has its pole at 1:

    - right of the pole, it falls from infinity toward its limit 1, which it approaches as ``1 + 2^-x``;
    - left of the pole, it falls from 0 at -2 toward minus infinity;
    - below -2, it has its trivial zeros at the negative even integers, and between each 2 of them a hump whose extremum
      grows faster than any exponential toward minus infinity, about as ``Gamma(1 - x)/(2*pi)^(1 - x)``.

    - ``r`` is the root at ``c = 0``: a trivial zero, where ``zeta(r)`` is 0, or any x above -2 other than the pole,
      where the root is a crossing of the level ``zeta(r)``.
    - ``d1`` and ``d2`` are the distances from the root to the lower and the upper bound.

    A tuple is valid only when the interval holds 1 root and no pole at ``c = 0``:

    - around a trivial zero, both distances are below 2, so that the interval leaves out the next zeros, and the hump
      left of the zero is low enough that ``abs(f)`` stays at or below `HIGHEST_ABS_FUNCTION_VALUE`;
    - for a root between -2 and 1, the interval lies in ``[-2, 1)``, where ``zeta`` falls monotonically;
    - for a root above 1, the interval lies above 1, where ``zeta`` falls monotonically too.

    ``c`` shifts x, so the root lies at ``x = r + c``.

    The formula computes ``zeta(r + offset) - zeta(r)`` with `riemann_zeta_difference`, where ``offset = x - c - r``:

    - above -2, `riemann_zeta_difference` subtracts the 2 values term by term in the Euler-Maclaurin sum of ``zeta``,
      each term in a form proportional to ``offset``, so that the difference does not cancel next to the root, also on
      the near-flat approach of ``zeta`` to its limit 1;
    - around a trivial zero, ``zeta(r)`` is 0, and the factor ``sin(pi*x/2)`` of the reflection formula is computed
      from ``r + offset`` held without rounding as a double-double.

    References:
        - NIST Digital Library of Mathematical Functions, §25.2 for the definition, and §25.4 for the reflection
          formula and the trivial zeros. https://dlmf.nist.gov/25.2
    """

    number = (2, 7, 10, 1)
    name = "Riemann zeta function"
    stable_id = "co01x8tl"
    param_names = ("r", "d1", "d2")

    @staticmethod
    def parametrized_fun(x: float, c: float, r: float, d1: float, d2: float) -> float:
        """Evaluate ``zeta(r + offset) - zeta(r)`` with `riemann_zeta_difference`, at ``offset = x - c - r``."""
        return riemann_zeta_difference(offset_from_root(x, c, r), r)

    def interval_bounds(self, r: float, d1: float, d2: float) -> tuple[float, float]:
        """Return the interval ``[r - d1, r + d2]``."""
        return (r - d1, r + d2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 6 recipes: the trivial zeros, crossings on both sides of the pole, and on the approach to the limit 1.

        - The trivial zeros: ``r`` at the even integers nearest to ``-2^(1 + 0.5*i)``, from -2 to -256. At a large
          ``|r|``, the hump on the left of the zero is about ``(r/(2*pi))^2`` times as high as the one on its right, and
          the empirical difficulty index (EDI) rises with that factor. The tuples whose hump exceeds
          `HIGHEST_ABS_FUNCTION_VALUE` are not valid.
        - Left of the pole: at ``r = 0.99``, where ``zeta`` is close to ``-1/(1 - x)``, the upper bound 0.001 to 0.009
          below the pole; at ``r = 0``, the upper bound 0.1 to 0.9 below the pole.
        - Right of the pole: at ``r = 1.01``, ``d1`` from 0.1 to 0.9 times the root's distance from the pole; at
          ``r = 1.5``, ``d1`` from 0.5 to 0.9 times that distance. Toward the upper bound, ``zeta`` approaches 1, and
          the EDI rises with ``d2``.
        - On the approach of ``zeta`` to its limit 1: ``r`` at 4, 16 and 64, where ``zeta(x) - 1`` is about ``2^-x``,
          so that the level ``zeta(r)`` lies about ``2^-r`` above the limit 1.
        """
        return (
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 1.0, 8.0, 0.5, ParamNotation.NEG_POW2, ParamRounding.NEAREST_EVEN_INTEGER),
                    ParamAxis("d1", 0.5, 1.5, 0.5),
                    ParamAxis("d2", 0.5, 1.5, 0.5),
                ),
                summary=(
                    "The root is a trivial zero. From $-8$ leftward, test problems get harder, because the hump left "
                    "of the root increasingly outgrows the one on its right."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.99, 0.99, 1.0),
                    ParamAxis("d1", -4.0, 1.5, 0.5, ParamNotation.POW2),
                    ParamAxis("d2", 0.001, 0.009, 0.002),
                ),
                summary=(
                    "The root lies just left of the pole, with the upper bound even closer. The function falls steeply "
                    "toward that bound."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 0.0, 0.0, 1.0),
                    ParamAxis("d1", 0.5, 2.0, 0.5),
                    ParamAxis("d2", 0.1, 0.9, 0.2),
                ),
                summary=(
                    "The root lies well left of the pole, where the function falls more gradually than close to it."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 1.01, 1.01, 1.0),
                    ParamAxis("d1", 0.001, 0.009, 0.004),
                    ParamAxis("d2", -6.0, 8.0, 1.0, ParamNotation.POW2),
                ),
                summary=(
                    "The root lies just right of the pole, with the lower bound even closer. Test problems get harder "
                    "as the interval reaches further into the function's flat part."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 1.5, 1.5, 1.0),
                    ParamAxis("d1", 0.25, 0.45, 0.05),
                    ParamAxis("d2", -2.0, 6.0, 2.0, ParamNotation.POW2),
                ),
                summary=(
                    "The root lies well right of the pole, where the function falls more gradually than close to it."
                ),
            ),
            ParamProductGrid(
                axes=(
                    ParamAxis("r", 2.0, 6.0, 2.0, ParamNotation.POW2),
                    ParamAxis("d1", -1.0, 1.0, 1.0, ParamNotation.POW2),
                    ParamAxis("d2", -1.0, 7.0, 2.0, ParamNotation.POW2),
                ),
                summary=(
                    "The root lies where the function levels off toward its limit 1. Test problems get harder as the "
                    "interval extends further beyond the root."
                ),
            ),
        )

    def is_param_tuple_valid(self, r: float, d1: float, d2: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        lower, upper = self.interval_bounds(r, d1, d2)
        if not (d1 > 0.0 and d2 > 0.0):
            return False
        elif r > 1.0:
            return lower > 1.0
        elif r > -2.0:
            return lower >= -2.0 and upper < 1.0
        elif r == 2.0 * round(0.5 * r) and d1 < 2.0 and d2 < 2.0:
            # ``|f|`` is largest at a hump inside the interval, where the search for the c-range does not check it.
            #
            # The c-range ends where f no longer has opposite signs at the bounds, so ``x - c`` stays between the zeros
            # ``r - 2`` and ``r + 2`` for every ``c``.
            #
            # The reflection formula gives ``|zeta(x)|`` as
            # ``2*(2*pi)^(x - 1)*|sin(pi*x/2)|*Gamma(1 - x)*zeta(1 - x)``. Where ``|zeta|`` nears
            # `HIGHEST_ABS_FUNCTION_VALUE`, ``(2*pi)^(x - 1)*Gamma(1 - x)`` grows as x decreases, and
            # ``2*zeta(1 - x)`` is below 2.1. Therefore 2.1 times the value of ``(2*pi)^(x - 1)*Gamma(1 - x)`` at
            # ``x = r - 2`` is an upper bound of ``|zeta|``.
            highest_possible_abs_value = 2.1 * (2.0 * math.pi) ** (r - 3.0) * gamma_function(3.0 - r)
            return highest_possible_abs_value <= HIGHEST_ABS_FUNCTION_VALUE
        else:
            return False

    test_cases = (
        FormulaTestCase.value(params={"r": -4.0, "d1": 1.0, "d2": 1.0}, x=-4.0, c=0.0, expected=0.0),
        FormulaTestCase.value(params={"r": -4.0, "d1": 1.0, "d2": 1.0}, x=-3.75, c=0.25, expected=0.0),
        # zeta(-3) - zeta(-4) = 1/120
        FormulaTestCase.value(params={"r": -4.0, "d1": 1.0, "d2": 1.0}, x=-3.0, c=0.0, expected=1.0 / 120.0),
        # zeta(0) - zeta(0.5) = -1/2 + 1.4603545088095868
        FormulaTestCase.value(
            params={"r": 0.5, "d1": 1.0, "d2": 0.25}, x=0.0, c=0.0, expected=0.9603545088095868, rtol=1e-14
        ),
        # zeta(4) - zeta(2) = pi^4/90 - pi^2/6
        FormulaTestCase.value(
            params={"r": 2.0, "d1": 0.5, "d2": 4.0}, x=4.0, c=0.0, expected=-0.5626108331370882, rtol=1e-14
        ),
        FormulaTestCase.invalid(params={"r": 2.0, "d1": 0.0, "d2": 0.5}),  # the root on the lower bound
        FormulaTestCase.invalid(params={"r": -3.0, "d1": 0.5, "d2": 0.5}),  # not a trivial zero
        FormulaTestCase.invalid(params={"r": -4.0, "d1": 2.0, "d2": 0.5}),  # the zero at -6 on the lower bound
        FormulaTestCase.invalid(params={"r": 0.5, "d1": 0.25, "d2": 0.5}),  # the pole on the upper bound
        FormulaTestCase.invalid(params={"r": 1.5, "d1": 0.5, "d2": 1.0}),  # the pole on the lower bound
        FormulaTestCase.invalid(params={"r": -1.0, "d1": 1.5, "d2": 0.5}),  # the lower bound below -2
        FormulaTestCase.invalid(params={"r": -160.0, "d1": 1.0, "d2": 0.5}),  # the hump left of the zero is too high
        FormulaTestCase.interval_bounds(params={"r": 1.5, "d1": 0.25, "d2": 2.0}, expected=(1.25, 3.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RiemannZetaFunctionPresentation(FormulaPresentation, formula=RiemannZetaFunction):
    """This class declares what a reader sees of `RiemannZetaFunction`."""

    param_presentations = (
        ParamPresentation(
            "r",
            latex_symbol="r",
            meaning=r"The location of the root at $\c = 0$: a trivial zero of $\zeta$, or any $\x > -2$ other than 1.",
        ),
        ParamPresentation("d1", latex_symbol="d_1", meaning="The distance from the root to the lower bound."),
        ParamPresentation("d2", latex_symbol="d_2", meaning="The distance from the root to the upper bound."),
    )
    definitions = ()
    expression = r"\zeta(\x - \c) - \zeta(\param{r})"
    interval = r"[\param{r} - \param{d1}, \param{r} + \param{d2}]"
    summary = (
        "The Riemann zeta function minus a level, with 1 root: at a trivial zero between 2 humps whose heights grow "
        "faster than any exponential, a crossing of a level on either side of the pole at 1, or a crossing of a level "
        "on the near-flat approach to the limit 1."
    )
    notes = (
        r"$\zeta$ is the Riemann zeta function, continued to the whole real line apart from its pole at 1.",
        root_moves_by_c_note(r"\param{r}"),
        offset_from_root_note(r"\param{r}"),
        r"Above $-2$, the formula subtracts the 2 values of $\zeta$ term by term in its Euler-Maclaurin sum, each term "
        r"in a form proportional to $\Delta$, so that the formula keeps full precision next to the root, also where "
        r"both values lie close to the limit 1.",
    )
    param_conditions = (
        r"$\param{d1} > 0$ and $\param{d2} > 0$",
        r"$\param{r}$ is a negative even integer, with $\param{d1} < 2$ and $\param{d2} < 2$; or "
        r"$-2 < \param{r} < 1$, with the interval inside $[-2, 1)$; or $\param{r} > 1$, with the interval above 1",
        r"for a negative even $\param{r}$, $|f| \le 10^{150}$ for every $\c$ of the benchmark, because some solvers "
        "square the function's values",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
