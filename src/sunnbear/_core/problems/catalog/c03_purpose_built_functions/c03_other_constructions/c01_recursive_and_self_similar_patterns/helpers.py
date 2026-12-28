"""This module holds the recursion, parameter conditions, displayed expression and texts of the recursive wobbles."""

import numba

from sunnbear._core.problems.core import ParamConditionsEnum, ParamTupleValidity
from sunnbear._core.problems.presentation import ParamPresentation

# The last step computes a product of about ``(s*g)^3``, with the scale ``s = q^(n-1)`` and ``g`` the value of the step
# before. That product overflows float64 for a scale above about 10^102; `_HIGHEST_SCALE` keeps the scales below that.
_HIGHEST_SCALE = 1e100


# The formulas' `parametrized_fun` calls this function, so numba compiles it, and it stays a module-level function.
@numba.njit
def apply_wobble_steps(x: float, n_steps: int, q: float) -> float:
    """Return ``g_n(x)`` for ``n = n_steps``, with ``g_0(x) = x`` and ``g_i(x) = w(s_i*g_(i-1)(x))/s_i``.

    ``w(t) = t*(t - 1)*(t + 1)/(1 + t^2)`` has the roots -1, 0 and 1. Far from these roots, it stays close to the line
    ``t``. With the scale ``s_i = q^(i-1)``, each step's wobble is ``q`` times as small as that of the step before.

    Each step keeps the roots of ``g_(i-1)``, and adds a root wherever ``g_(i-1)`` passes ``1/s_i`` or ``-1/s_i``.
    """
    g = x
    for i in range(n_steps):
        scale = q**i
        t = scale * g
        g = t * (t - 1.0) * (t + 1.0) / (1.0 + t * t) / scale
    return g


class RecursiveWobbleParamConditions(ParamConditionsEnum):
    """`RecursiveWobbleParamConditions` holds the parameter conditions that the recursive wobbles share."""

    N_IS_POSITIVE_INTEGER = r"$\param{n}$ is an integer of at least 1"
    Q_IS_AT_LEAST_2 = r"$\param{q} \ge 2$"
    LARGEST_SCALE_IS_NOT_TOO_LARGE = r"$\param{q}^{\param{n} - 1} \le 10^{100}$, so that $f$ does not overflow"


def check_recursive_wobble_param_tuple_validity(n: float, q: float) -> ParamTupleValidity:
    """Check the conditions in `RecursiveWobbleParamConditions`."""
    conditions = RecursiveWobbleParamConditions
    if not (n >= 1.0 and n == round(n)):
        return ParamTupleValidity.new_invalid(conditions.N_IS_POSITIVE_INTEGER)
    elif not q >= 2.0:
        return ParamTupleValidity.new_invalid(conditions.Q_IS_AT_LEAST_2)
    elif not q ** (n - 1.0) <= _HIGHEST_SCALE:
        return ParamTupleValidity.new_invalid(conditions.LARGEST_SCALE_IS_NOT_TOO_LARGE)
    else:
        return ParamTupleValidity.new_valid()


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

# These lines of a formula's `definitions` display the step that `apply_wobble_steps` repeats.
RECURSIVE_WOBBLE_STEP_DEFINITIONS = (
    (r"\fn{w}(\x)", r"\frac{\x (\x - 1) (\x + 1)}{1 + \x^2}"),
    (r"\fn{h}_i(\x)", r"\frac{\fn{w}(\param{q}^{i - 1} \, \x)}{\param{q}^{i - 1}}"),
)

# This expression displays `apply_wobble_steps` at ``x - c``.
RECURSIVE_WOBBLE_EXPRESSION = r"(\fn{h}_{\param{n}} \circ \cdots \circ \fn{h}_1)(\x - \c)"

RECURSIVE_WOBBLE_NOTES = (
    r"Step $i$ applies $\fn{h}_i$. $\fn{w}$ has the roots $-1$, 0 and 1. Far from these roots, $\fn{w}$ stays close to "
    r"the line $\x$.",
    r"For $\param{q} < 3.33$, each step after the first adds only 1 root on each side, outside the outermost root, so "
    r"the function has $2 \param{n} + 1$ roots, which lie ever closer together toward the outermost ones.",
    r"For $\param{q} > 4.24$, each step splits every root into 3, which gives $3^{\param{n}}$ roots.",
    r"For $\param{q}$ from 3.33 to 4.24, the number of roots lies between $2 \param{n} + 1$ and $3^{\param{n}}$.",
)

# `SLOWLY_SHRINKING_WOBBLES_SENTENCE` holds for ``q < 3.33``, and `FAST_SHRINKING_WOBBLES_SENTENCE` for a ``q`` that is
# close to 4.24 or larger; `RECURSIVE_WOBBLE_NOTES` gives the number of roots in each range.
SLOWLY_SHRINKING_WOBBLES_SENTENCE = (
    "The wobbles shrink slowly, so each one after the first adds only 2 roots: 1 left and 1 right of all the others."
)
FAST_SHRINKING_WOBBLES_SENTENCE = "The wobbles shrink fast, so each one splits most or all of the roots into 3."
