"""This module holds what the recursive wobbles share: the recursion, their parameters, recipes and texts."""

import numba

from sunnbear._core.problems.core import (
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamSubsetGrid,
    ParamTable,
)
from sunnbear._core.problems.presentation import ParamPresentation

# The last step computes a product of about ``(s*g)^3``, with the scale ``s = q^(n-1)`` and ``g`` the value of the step
# before. That product overflows float64 for a scale above about 10^102; `_HIGHEST_SCALE` keeps the scales below that.
_HIGHEST_SCALE = 1e100


# The formulas' `parametrized_fun` calls this function, so numba compiles it, and it stays a module-level function.
@numba.njit
def apply_wobble_steps(x: float, n_steps: int, q: float) -> float:
    """Return ``g_n(x)`` for ``n = n_steps``, with ``g_0(x) = x`` and ``g_i(x) = w(s_i*g_(i-1)(x))/s_i``.

    ``w(t) = t*(t - 1)*(t + 1)/(1 + t^2)`` has the roots -1, 0 and 1, and stays close to the line ``t`` away from them.
    The scale ``s_i = q^(i-1)`` makes the wobble of step ``i`` ``q`` times as small as that of the step before.
    """
    g = x
    for i in range(n_steps):
        scale = q**i
        t = scale * g
        g = t * (t - 1.0) * (t + 1.0) / (1.0 + t * t) / scale
    return g


def is_recursive_wobble_param_tuple_valid(n: float, q: float) -> bool:
    """Check the parameter conditions listed in `RECURSIVE_WOBBLE_PARAM_CONDITIONS`."""
    return n >= 1.0 and n == round(n) and q >= 2.0 and q ** (n - 1.0) <= _HIGHEST_SCALE


def recursive_wobble_recipes(*, highest_n_at_medium_q: float, highest_n_at_large_q: float) -> tuple[ParamRecipe, ...]:
    """Return the 4 recipes of a recursive wobble: 1 step, and more steps at a small, a medium and a large ``q``.

    - At ``n = 1`` the function does not depend on ``q``, so 1 tuple holds that case.
    - The small ``q`` lie below 3.33, where each step after the first adds only 1 root on each side. ``n`` ends at 40,
      where the scale ``q^(n-1)`` reaches about 10^12 at ``q = 2``: beyond that scale, the wobbles are smaller than the
      solvers' tolerance.
    - A larger ``q`` reaches that scale in fewer steps, so the sweep of ``n`` ends earlier.

    Args:
        highest_n_at_medium_q: The largest ``n`` of the recipe at a medium ``q``.
        highest_n_at_large_q: The largest ``n`` of the recipe at a large ``q``.
    """
    return (
        ParamTable(
            names=("n", "q"),
            rows=((1.0, 2.0),),
            summary=r"One step: $\param{n} = 1$, where the function does not depend on $\param{q}$.",
        ),
        ParamSubsetGrid(
            axes=(ParamAxis("n", 2.0, 40.0, 1.0), ParamAxis("q", 2.0, 3.3, 0.1)),
            n_tuples=130,
            summary=(
                r"Small $\param{q}$: $\param{q}$ from 2 to 3.3, where each step after the first adds only 1 root on "
                r"each side, and $\param{n}$ from 2 to 40."
            ),
        ),
        ParamProductGrid(
            axes=(ParamAxis("n", 2.0, highest_n_at_medium_q, 1.0), ParamAxis("q", 4.0, 10.0, 0.5)),
            summary=(
                rf"Medium $\param{{q}}$: $\param{{q}}$ from 4 to 10, and $\param{{n}}$ from 2 to "
                rf"{highest_n_at_medium_q:.0f}; more steps add wobbles that a solver does not resolve."
            ),
        ),
        ParamProductGrid(
            axes=(
                ParamAxis("n", 2.0, highest_n_at_large_q, 1.0),
                ParamAxis("q", 1.2, 3.0, 0.2, ParamNotation.POW10),
            ),
            summary=(
                rf"Large $\param{{q}}$: $\param{{q}}$ from $10^{{1.2}}$ to $10^3$, and $\param{{n}}$ from 2 to "
                rf"{highest_n_at_large_q:.0f}; more steps add wobbles that a solver does not resolve."
            ),
        ),
    )


# ==================================================================================================
#  Presentation texts
# ==================================================================================================
RECURSIVE_WOBBLE_PARAM_PRESENTATIONS = (
    ParamPresentation("n", latex_symbol="n", meaning="The number of steps, each of which adds a smaller wobble."),
    ParamPresentation(
        "q",
        latex_symbol="q",
        meaning="The factor by which the wobble shrinks from each step to the next.",
    ),
)

RECURSIVE_WOBBLE_PARAM_CONDITIONS = (
    r"$\param{n}$ is an integer of at least 1",
    r"$\param{q} \ge 2$",
    r"$\param{q}^{\param{n} - 1} \le 10^{100}$, so that $f$ does not overflow",
)

NUMBER_OF_ROOTS_NOTE = (
    r"For $\param{q} < 3.33$, each step after the first adds only 1 root on each side, outside the outermost root, so "
    r"the function has $2 \param{n} + 1$ roots, which lie ever closer together toward the outermost ones. For "
    r"$\param{q} > 4.24$, each step splits every root into 3, which gives $3^{\param{n}}$ roots. In between, the "
    r"number of roots lies between these 2 counts."
)
