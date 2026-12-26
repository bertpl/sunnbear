"""This module holds the shared helpers of candidate validation's checks."""

from sunnbear._core.problems.core import XCFun
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE


def compute_function_value_if_within_limit(xc_fun: XCFun, x: float, c: float) -> float | None:
    """Return ``f(x, c)``, or ``None`` when ``f`` raises or ``abs(f(x, c))`` is not within the limit.

    The limit is `HIGHEST_ABS_FUNCTION_VALUE`, so an infinity or NaN is not within it either.

    Without numba's compilation, a formula can return a complex number where its compiled form returns NaN, e.g. for
    ``x**0.5`` at a negative ``x``; `float` raises for a complex number, so this function
    returns ``None`` for it too.
    """
    try:
        value = float(xc_fun(x, c))
    except Exception:  # noqa: BLE001 — whatever f raises counts as a value beyond the limit
        return None
    if abs(value) <= HIGHEST_ABS_FUNCTION_VALUE:
        return value
    else:
        return None
