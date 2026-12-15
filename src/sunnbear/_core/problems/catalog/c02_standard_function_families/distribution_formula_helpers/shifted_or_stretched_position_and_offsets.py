"""This module holds the map of x onto a density's own axis for a formula that declares `ShiftsOrStretchesX`.

The density's support runs from 0 to an upper end, ``math.inf`` on a half-line. ``c`` shifts the density, so the root
lies at ``x = r + c``, unless the shift would move an end of the support toward the nearer bound of the interval:

- for ``c > 0``, the shift would move the lower end 0 toward the lower bound, so x is stretched about 0 instead;
- for ``c < 0`` on a bounded support, the shift would move the upper end toward the upper bound, so x is stretched
  about the upper end instead;
- for ``c < 0`` on a half-line, and for ``c = 0``, x is shifted.

Each stretch keeps its end in place and moves the root to ``r + c``, as the shift would; no end comes closer to its
bound than at ``c = 0``. This way of applying ``c`` is `ShiftsOrStretchesX`.
"""

import math

import numba

from sunnbear._core.problems.catalog.c02_standard_function_families.formula_helpers import offset_from_root


@numba.njit
def shifted_or_stretched_position_and_offsets(
    x: float, c: float, r: float, upper_end: float
) -> tuple[float, float, float]:
    """Return the position ``y`` of ``x`` on the density's own axis, ``upper_end - y`` and ``u = y - r``.

    The map is affine, ``y = (x - x_lower)*stretch_factor``, with ``x_lower`` where the lower end 0 lies on the x-axis.
    Each of the 3 values is computed from a difference that is exact where the value is small:

    - ``y`` from ``x - x_lower``, next to the lower end;
    - ``upper_end - y`` from ``x_upper - x``, next to the upper end, with ``x_upper`` where the upper end lies;
    - ``u`` from `offset_from_root` times ``stretch_factor``, next to the root.

    Args:
        x: The x-value.
        c: The value of ``c``.
        r: The root's location on the density's axis at ``c = 0``, inside the support.
        upper_end: The support's upper end, or ``math.inf`` for a half-line.
    """
    u = offset_from_root(x, c, r)
    if c > 0.0:
        # x is stretched about the lower end 0, which stays at x = 0
        stretch_factor = r / (r + c)
        return x * stretch_factor, (upper_end - x) * stretch_factor + upper_end * (c / (r + c)), u * stretch_factor
    elif c < 0.0 and upper_end < math.inf:
        # x is stretched about the upper end, which stays at x = upper_end; the lower end lies at
        # x = upper_end*c/(upper_end - r)
        stretch_factor = (upper_end - r) / (upper_end - r - c)
        return (
            (x - upper_end * (c / (upper_end - r))) * stretch_factor,
            (upper_end - x) * stretch_factor,
            u * stretch_factor,
        )
    else:
        return x - c, upper_end - (x - c), u
