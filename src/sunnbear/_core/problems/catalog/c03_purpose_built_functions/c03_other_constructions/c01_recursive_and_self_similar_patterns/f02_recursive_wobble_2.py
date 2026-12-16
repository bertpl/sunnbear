"""This formula is a signed power of recursive wobble 1, so that the formula's roots are all steep or all flat."""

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
from sunnbear._core.utils.math_functions import signed_power

from .helpers import (
    RECURSIVE_WOBBLE_EXPRESSION,
    RECURSIVE_WOBBLE_NOTES,
    RECURSIVE_WOBBLE_PARAM_CONDITIONS,
    RECURSIVE_WOBBLE_PARAM_PRESENTATIONS,
    RECURSIVE_WOBBLE_STEP_DEFINITIONS,
    apply_wobble_steps,
    is_recursive_wobble_param_tuple_valid,
)

# ``abs(g_n(x - c))`` is at most ``abs(x - c)``, which is at most 6 while the center ``x = c`` lies on the interval.
# 6^300 is about 10^233, below float64's largest value of about 10^308, so f does not overflow for a power up to
# `_HIGHEST_POWER`.
_HIGHEST_POWER = 300.0


class RecursiveWobble2(Formula):
    """`RecursiveWobble2` is ``sign(g)*abs(g)^p`` on ``[-3, 3]``, with ``g = g_n(x - c)`` as in `RecursiveWobble1`.

    `RecursiveWobble2` has the roots of `RecursiveWobble1` at the same ``n``, ``q`` and ``c``, and the power ``p`` sets
    how `RecursiveWobble2` crosses 0 at each of them:

    - for ``0 < p < 1``, its slope is infinite at every root;
    - for ``p > 1``, up to `_HIGHEST_POWER`, it is flat at every root;
    - ``p = 1`` would give `RecursiveWobble1` itself, so it is not a valid value.

    ``n`` and ``q`` are the parameters of `RecursiveWobble1`: the number of steps, an integer of at least 1, and the
    ratio between the scales of 2 steps in a row, at least 2.

    ``c`` shifts x, so the center of the pattern, which is a root for every ``n``, lies at ``x = c``.
    """

    number = (3, 3, 1, 2)
    name = "Recursive wobble 2"
    param_names = ("n", "q", "p")

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float, q: float, p: float) -> float:
        """Evaluate the signed power of ``g_n(x - c)``."""
        return signed_power(apply_wobble_steps(x - c, int(n), q), p)

    def interval_bounds(self, n: float, q: float, p: float) -> tuple[float, float]:
        """Return the interval ``[-3, 3]``."""
        return (-3.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return 3 recipes: 1 step, and more steps at a small and at a medium to large ``q``.

        - Every recipe sweeps ``p`` over the same values, below 1 for steep roots and above 1 for flat roots. The sweep
          passes ``p = 1``, which `is_param_tuple_valid` drops.
        - At ``n = 1`` the function does not depend on ``q``, so ``q`` has 1 value there.
        - At a medium to large ``q``, the wobbles fall below the solvers' tolerance after fewer steps than at a small
          ``q``, so ``n`` ends at 5 there and at 40 at a small ``q``.
        """
        p_axis = ParamAxis("p", -3.0, 4.0, 0.25, ParamNotation.POW2)
        return (
            ParamProductGrid(
                axes=(ParamAxis("n", 1.0, 1.0, 1.0), ParamAxis("q", 2.0, 2.0, 1.0), p_axis),
                summary=(
                    r"One step: $\param{n} = 1$, where the function does not depend on $\param{q}$, and $\param{p}$ "
                    r"from $2^{-3}$ to $2^4$."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("n", 2.0, 40.0, 1.0), ParamAxis("q", 2.0, 3.0, 0.05), p_axis),
                n_tuples=220,
                summary=(
                    r"Small $\param{q}$: $\param{q}$ from 2 to 3, where each step after the first adds only 1 root on "
                    r"each side, $\param{n}$ from 2 to 40, and $\param{p}$ from $2^{-3}$ to $2^4$."
                ),
            ),
            ParamSubsetGrid(
                axes=(ParamAxis("n", 2.0, 5.0, 1.0), ParamAxis("q", 2.0, 10.0, 0.25, ParamNotation.POW2), p_axis),
                n_tuples=130,
                summary=(
                    r"Medium to large $\param{q}$: $\param{q}$ from $2^2$ to $2^{10}$, $\param{n}$ from 2 to 5, and "
                    r"$\param{p}$ from $2^{-3}$ to $2^4$."
                ),
            ),
        )

    def is_param_tuple_valid(self, n: float, q: float, p: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return is_recursive_wobble_param_tuple_valid(n, q) and 0.0 < p <= _HIGHEST_POWER and p != 1.0

    test_cases = (
        FormulaTestCase.value(
            params={"n": 1.0, "q": 2.0, "p": 2.0}, x=2.0, c=0.0, expected=1.44, rtol=1e-14
        ),  # (6/5)^2
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0, "p": 0.5}, x=1.0, c=0.0, expected=0.0),  # an outer root
        # g_1(1/2) = -3/10
        FormulaTestCase.value(params={"n": 1.0, "q": 2.0, "p": 2.0}, x=0.75, c=0.25, expected=-0.09, rtol=1e-14),
        # g_2(2) = 714/845
        FormulaTestCase.value(
            params={"n": 2.0, "q": 2.0, "p": 0.5}, x=2.0, c=0.0, expected=(714.0 / 845.0) ** 0.5, rtol=1e-14
        ),
        FormulaTestCase.value(
            params={"n": 40.0, "q": 2.0, "p": 0.5}, x=0.5, c=0.5, expected=0.0
        ),  # the center is a root
        FormulaTestCase.invalid(params={"n": 0.0, "q": 2.0, "p": 2.0}),
        FormulaTestCase.invalid(params={"n": 1.5, "q": 2.0, "p": 2.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "q": 1.5, "p": 2.0}),
        FormulaTestCase.invalid(params={"n": 40.0, "q": 1000.0, "p": 2.0}),  # the scale 10^117 is too large
        FormulaTestCase.invalid(params={"n": 2.0, "q": 2.0, "p": 0.0}),
        FormulaTestCase.invalid(params={"n": 2.0, "q": 2.0, "p": 1.0}),  # p = 1 gives recursive wobble 1
        FormulaTestCase.invalid(params={"n": 2.0, "q": 2.0, "p": 400.0}),
        FormulaTestCase.interval_bounds(params={"n": 2.0, "q": 2.0, "p": 2.0}, expected=(-3.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RecursiveWobble2Presentation(FormulaPresentation, formula=RecursiveWobble2):
    """This class declares what a reader sees of `RecursiveWobble2`."""

    param_presentations = (*RECURSIVE_WOBBLE_PARAM_PRESENTATIONS, ParamPresentation("p", latex_symbol="p"))
    definitions = RECURSIVE_WOBBLE_STEP_DEFINITIONS
    expression = rf"\signedpower{{\left[{RECURSIVE_WOBBLE_EXPRESSION}\right]}}{{\param{{p}}}}"
    interval = "[-3, 3]"
    summary = (
        r"Recursive wobble 1, a line that gets a smaller wobble at every step, raised to a power with its sign kept. "
        r"The power keeps the many roots of recursive wobble 1, and makes them all steep for $\param{p} < 1$ and all "
        r"flat for $\param{p} > 1$."
    )
    notes = (
        *RECURSIVE_WOBBLE_NOTES,
        r"$\param{p} = 1$ would give recursive wobble 1, so it is not a valid value.",
        r"Up to $\param{p} = 2^4$, the largest power in the recipes, $f$ underflows to 0 only where recursive wobble 1 "
        r"is smaller than about $10^{-20}$. Next to each root, that band is far narrower than the solvers' tolerance, "
        r"so $f$ needs no tiny linear term there.",
    )
    param_conditions = (
        *RECURSIVE_WOBBLE_PARAM_CONDITIONS,
        r"$0 < \param{p} \le 300$, so that $f$ stays finite",
        r"$\param{p} \ne 1$",
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
