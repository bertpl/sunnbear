"""This module holds the parameter conditions that the density and the CDF formulas share."""

from sunnbear._core.problems.catalog.presentation_notes import c_range_too_narrow_reason
from sunnbear._core.problems.core import ParamConditionsEnum


# ==================================================================================================
#  Densities
# ==================================================================================================
class DensityParamConditions(ParamConditionsEnum):
    """`DensityParamConditions` holds the conditions of every density formula."""

    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$"
    DENSITY_AT_ROOT_IS_LARGE_ENOUGH = (
        r"$\fn{p}(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = (
        r"$f$ has opposite signs at the 2 bounds at $\c = 0$, so that the interval leaves out the 2nd root, at the "
        r"same level on the density's other flank"
    )
    FUNCTION_IS_NONZERO_AT_BOUNDS = (
        r"$|f| \ge 2^{-1000}$ at the 2 bounds at $\c = 0$, so that $f$ does not underflow to 0 toward a bound"
    )


class DensityRootAwayFromOriginParamConditions(ParamConditionsEnum):
    """`DensityRootAwayFromOriginParamConditions` holds the condition of a density whose root can lie close to 0."""

    ROOT_IS_AWAY_FROM_ORIGIN = (
        rf"$|\param{{r}}| \ge 10^{{-6}}$, so that the root lies away from 0, {c_range_too_narrow_reason()}"
    )


class DensitySupportEndParamConditions(ParamConditionsEnum):
    """`DensitySupportEndParamConditions` holds the extra condition of a density whose support has an end."""

    INTERVAL_LIES_INSIDE_SUPPORT = r"the interval lies inside the support of $\fn{p}$"


class DensityPoleParamConditions(ParamConditionsEnum):
    """`DensityPoleParamConditions` holds the extra condition of a density that can have a pole at a support end."""

    NO_BOUND_LIES_ON_POLE = r"no bound lies on an end of the support where $\fn{p}$ has a pole"


class PeriodicDensityParamConditions(ParamConditionsEnum):
    """`PeriodicDensityParamConditions` holds the extra conditions of a density of a periodic distribution."""

    ROOT_LIES_ON_FALLING_FLANK = r"$0 < \param{r} < \pi$, the root on the falling flank"
    INTERVAL_IS_SHORTER_THAN_PERIOD = (
        r"the interval spans less than 1 period, $(\param{d1} + \param{d2}) \param{r} < 2 \pi$"
    )


# ==================================================================================================
#  CDFs
# ==================================================================================================
class CDFParamConditions(ParamConditionsEnum):
    """`CDFParamConditions` holds the conditions of every CDF formula.

    A CDF increases, so f has no 2nd root, and f has opposite signs at the bounds unless f rounds to 0 at a bound. The
    notes write the density as F', the CDF's derivative, so that a CDF formula's presentation need not define a density
    function p.
    """

    DISTANCES_ARE_POSITIVE = r"$\param{d1} > 0$ and $\param{d2} > 0$"
    DENSITY_AT_ROOT_IS_LARGE_ENOUGH = (
        r"the density at the root, $\fn{F}'(\param{r})$, is at least $2^{-1000}$, so that $f$ stays nonzero on both "
        r"sides of the root"
    )
    BOUNDS_HAVE_OPPOSITE_SIGNS = r"$f$ has opposite signs at the 2 bounds at $\c = 0$"
    FUNCTION_IS_NONZERO_AT_BOUNDS = (
        r"$|f| \ge 2^{-1000}$ at the 2 bounds at $\c = 0$, so that $f$ does not underflow to 0 toward a bound"
    )


class CDFSupportEndParamConditions(ParamConditionsEnum):
    """`CDFSupportEndParamConditions` holds the extra condition of a CDF whose support has an end."""

    INTERVAL_LIES_INSIDE_SUPPORT = r"the interval lies inside the support of the distribution"
