"""This module holds the map of x onto a function's own axis for a formula that declares `ShiftsOrStretchesX`.

The function's domain runs from 0 to an upper end, ``math.inf`` on a half-line. ``c`` shifts the function, so the root
lies at ``x = r + c``, unless the shift would move an end of the domain toward the nearer bound of the interval:

- for ``c > 0``, the shift would move the lower end 0 toward the lower bound, so x is stretched about 0 instead;
- for ``c < 0`` on a bounded domain, the shift would move the upper end toward the upper bound, so x is stretched
  about the upper end instead;
- for ``c < 0`` on a half-line, and for ``c = 0``, x is shifted.

Each stretch keeps its end in place and moves the root to ``r + c``, as the shift would; no end comes closer to its
bound than at ``c = 0``. This way of applying ``c`` is `ShiftsOrStretchesX`.
"""

import math

import numba

from sunnbear._core.utils.math_functions import offset_from_root


@numba.njit
def shifted_or_stretched_position_and_offsets(
    x: float, c: float, r: float, upper_end: float
) -> tuple[float, float, float]:
    """Return the position ``u`` of ``x`` on the function's own axis, ``upper_end - u`` and ``offset = u - r``.

    The map is affine, ``u = (x - x_lower)*stretch_factor``, with ``x_lower`` where the lower end 0 lies on the x-axis.
    Each of the 3 values is computed from a difference that is exact where the value is small:

    - ``u`` from ``x - x_lower``, next to the lower end;
    - ``upper_end - u`` from ``x_upper - x``, next to the upper end, with ``x_upper`` where the upper end lies;
    - ``offset`` from `offset_from_root` times ``stretch_factor``, next to the root.

    Args:
        x: The x-value.
        c: The value of ``c``.
        r: The root's location on the function's axis at ``c = 0``, inside the domain.
        upper_end: The domain's upper end, or ``math.inf`` for a half-line.
    """
    offset = offset_from_root(x, c, r)
    if c > 0.0:
        # x is stretched about the lower end 0, which stays at x = 0
        stretch_factor = r / (r + c)
        return x * stretch_factor, (upper_end - x) * stretch_factor + upper_end * (c / (r + c)), offset * stretch_factor
    elif c < 0.0 and upper_end < math.inf:
        # x is stretched about the upper end, which stays at x = upper_end; the lower end lies at
        # x = upper_end*c/(upper_end - r)
        stretch_factor = (upper_end - r) / (upper_end - r - c)
        return (
            (x - upper_end * (c / (upper_end - r))) * stretch_factor,
            (upper_end - x) * stretch_factor,
            offset * stretch_factor,
        )
    else:
        return x - c, upper_end - (x - c), offset
