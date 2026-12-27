"""This module holds the first zeros of the Airy functions ``Ai`` and ``Bi``, and the checks that both formulas share.

Entry ``m - 1`` of each table holds the ``m``-th zero, counted from the right: ``a_m`` of ``Ai`` and ``b_m`` of ``Bi``
(DLMF 9.9). Each is the float64 nearest to the zero that mpmath's `airyaizero` or `airybizero` computed.

A formula places its root at or next to 1 of the first `_N_SELECTABLE_ZEROS` zeros. Each table holds 1 zero more,
because the interval around the last of these zeros must end before the next zero.
"""

import numba

AIRY_AI_ZEROS = (
    -2.338107410459767,
    -4.08794944413097,
    -5.520559828095551,
    -6.786708090071759,
    -7.944133587120853,
    -9.02265085334098,
    -10.040174341558085,
)
AIRY_BI_ZEROS = (
    -1.173713222709128,
    -3.271093302836353,
    -4.830737841662016,
    -6.169852128310251,
    -7.376762079367763,
    -8.491948846509388,
    -9.538194379346239,
)
_N_SELECTABLE_ZEROS = 6
# The parameter conditions of both formulas keep the interval above `LOWEST_BOUND`, and the root at or below
# `HIGHEST_ROOT`; both limits lie a little beyond the values that the recipes reach.
LOWEST_BOUND = -11.5
HIGHEST_ROOT = 8.0


# `airy_zero` is numba-compiled, because the formulas' compiled `parametrized_fun` calls it.
@numba.njit
def airy_zero(zeros: tuple[float, ...], m: float) -> float:
    """Return the ``m``-th zero in ``zeros``, 1 of this module's tables, for an integer ``m`` from 1 to its length."""
    return zeros[int(m) - 1]


def is_valid_airy_zero_index(m: float) -> bool:
    """Return whether ``m`` is the index of a zero for a root: an integer from 1 to `_N_SELECTABLE_ZEROS`."""
    return m == round(m) and 1.0 <= m <= _N_SELECTABLE_ZEROS


def is_only_zero_in_interval(zeros: tuple[float, ...], m: float, lower: float, upper: float) -> bool:
    """Return whether ``[lower, upper]``, which holds the ``m``-th zero, holds none of the 2 zeros next to it.

    ``m`` must satisfy `is_valid_airy_zero_index`: for any other ``m``, the function can read the wrong zeros.
    """
    if airy_zero(zeros, m + 1.0) >= lower:
        return False
    elif m == 1.0:
        return True
    else:
        return upper < airy_zero(zeros, m - 1.0)
