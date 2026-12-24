"""This module holds the first zeros of the Airy functions ``Ai`` and ``Bi``, and the checks that both formulas share.

Entry ``m - 1`` of each table holds the ``m``-th zero, counted from the right: ``a_m`` of ``Ai`` and ``b_m`` of ``Bi``
(DLMF 9.9). Each is the float64 nearest to the zero that mpmath's `airyaizero` or `airybizero` computed.

A formula places its root at or next to 1 of the first `_N_ZEROS_FOR_A_ROOT` zeros. Each table holds 1 zero more, which
bounds the interval of the last of them.
"""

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
_N_ZEROS_FOR_A_ROOT = 6


def is_airy_zero_index_in_table(m: float) -> bool:
    """Return whether a formula can place its root at the ``m``-th zero: whether ``m`` is an integer from 1 to 6."""
    return m == round(m) and 1.0 <= m <= _N_ZEROS_FOR_A_ROOT


def is_only_zero_in_interval(zeros: tuple[float, ...], m: float, lower: float, upper: float) -> bool:
    """Return whether ``[lower, upper]``, which holds the ``m``-th zero, holds none of the 2 zeros next to it."""
    i = int(m) - 1
    return zeros[i + 1] < lower and (i == 0 or upper < zeros[i - 1])
