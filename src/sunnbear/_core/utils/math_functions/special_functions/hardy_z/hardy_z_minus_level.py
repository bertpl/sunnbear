"""This module holds the public function of the package, the Hardy Z function minus a level."""

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble

from .euler_maclaurin_sum import hardy_z_by_euler_maclaurin
from .riemann_siegel_formula import LOWEST_T_OF_RIEMANN_SIEGEL_FORMULA, hardy_z_minus_level_by_riemann_siegel

# Where the float64 sum of the Riemann-Siegel formula gives an ``|Z(t) - level|`` below this value, the sum is computed
# again in double-double arithmetic.
_HIGHEST_VALUE_IN_DOUBLE_DOUBLE = 1e-3


@numba.njit
def hardy_z_minus_level(t: DoubleDouble, level: float) -> float:
    """Return ``Z(t) - level``, with ``Z`` the Hardy Z function, for a double-double ``t``.

    The absolute error is at most about 3e-15. For ``|t| >= 50``, it is at most about 1e-16 where ``|Z(t) - level|`` is
    below 0.001, so that the difference has the right sign also close to each root. The errors are verified up to
    ``|t| = 2^21``.

    ``t`` is a double-double, so that a caller can evaluate ``Z`` at a sum of float64 values without rounding that sum.

    The time per value grows as ``sqrt(|t|)``, from about 1 microsecond at 50 to about 20 microseconds at 2^21, and up
    to 10 times as much next to a root. The result is NaN where ``t`` is infinite or NaN.
    """
    if not math.isfinite(t.hi):
        return math.nan
    elif abs(t.hi) < LOWEST_T_OF_RIEMANN_SIEGEL_FORMULA:
        return hardy_z_by_euler_maclaurin(_absolute_value(t)) - level
    else:
        value = hardy_z_minus_level_by_riemann_siegel(_absolute_value(t), level, False)
        if abs(value) < _HIGHEST_VALUE_IN_DOUBLE_DOUBLE:
            value = hardy_z_minus_level_by_riemann_siegel(_absolute_value(t), level, True)
        return value


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _absolute_value(t: DoubleDouble) -> DoubleDouble:
    """Return ``|t|``."""
    if t.hi < 0.0:
        return DoubleDouble(-t.hi, -t.lo)
    else:
        return t
