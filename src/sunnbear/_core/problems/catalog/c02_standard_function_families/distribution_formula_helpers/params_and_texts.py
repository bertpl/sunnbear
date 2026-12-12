"""This module holds the parameters and the presentation texts that the density and the CDF formulas share."""

from sunnbear._core.problems.presentation import ParamPresentation

# `ROOT_AND_DISTANCE_PARAM_NAMES` names the last 3 parameters of every density and CDF formula: the root and the 2
# distances from the root to the bounds. In the parameter tuple, they come after the distribution's shape parameters.
ROOT_AND_DISTANCE_PARAM_NAMES = ("r", "d1", "d2")

# `ROOT_AND_DISTANCE_PARAM_PRESENTATIONS` presents the parameters `ROOT_AND_DISTANCE_PARAM_NAMES` to a reader, for a
# density or CDF formula whose interval is `interval_around_root`.
ROOT_AND_DISTANCE_PARAM_PRESENTATIONS = (
    ParamPresentation(
        "r", latex_symbol="r", meaning=r"The location of the root on the distribution's own x-axis, at $\c = 0$."
    ),
    ParamPresentation(
        "d1",
        latex_symbol="d_1",
        meaning=(
            r"The distance from the root to the lower bound, as a multiple of $|\param{r}|$, the root's distance to 0."
        ),
    ),
    ParamPresentation(
        "d2",
        latex_symbol="d_2",
        meaning=(
            r"The distance from the root to the upper bound, as a multiple of $|\param{r}|$, the root's distance to 0."
        ),
    ),
)

# This is the LaTeX form of the interval of `interval_around_root`.
INTERVAL_AROUND_ROOT_LATEX = r"[\param{r} - \param{d1} |\param{r}|, \param{r} + \param{d2} |\param{r}|]"

# This is the condition on the distances to the bounds of every density and CDF formula.
_POSITIVE_DISTANCES_CONDITION = r"$\param{d1} > 0$ and $\param{d2} > 0$"

# These are the conditions of `is_distribution_param_tuple_valid` for every density.
DENSITY_PARAM_CONDITIONS = (
    _POSITIVE_DISTANCES_CONDITION,
    r"$\fn{p}(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root",
    r"$f$ has opposite signs at the 2 bounds at $\c = 0$, so that the interval leaves out the 2nd root, at the same "
    r"level on the density's other flank",
)

# These are the conditions of `is_distribution_param_tuple_valid` for every CDF. A CDF increases, so f has no 2nd root.
# The conditions write the density as F', the CDF's derivative, so that a CDF formula's presentation need not define a
# density function p.
CDF_PARAM_CONDITIONS = (
    _POSITIVE_DISTANCES_CONDITION,
    r"the density at the root, $\fn{F}'(\param{r})$, is at least $2^{-1000}$, so that $f$ stays nonzero on both "
    r"sides of the root",
    r"$f$ has opposite signs at the 2 bounds at $\c = 0$",
)

# This is the shared part of `LOG_DENSITY_RATIO_NOTE` and `SHIFTS_OR_STRETCHES_X_LOG_DENSITY_RATIO_NOTE`.
_LOG_DENSITY_RATIO_FORM = (
    r"with $\tmp{D} = \ln(\fn{p}(\param{r} + \tmp{u})) - \ln(\fn{p}(\param{r}))$ written in a form that keeps full "
    r"precision next to the root, where $\tmp{u}$ is small. Where $\tmp{D} > \ln(2)$, the 2 values of $\fn{p}$ differ "
    r"by more than a factor 2, and they are subtracted."
)

# This is the note of every formula that shifts x and computes f from the logarithm of the ratio of the 2 values of p.
LOG_DENSITY_RATIO_NOTE = r"The expression equals $$\fn{p}(\x - \c) - \fn{p}(\param{r}),$$ " + _LOG_DENSITY_RATIO_FORM

# This is the note of every formula that declares `ShiftsOrStretchesX` and computes f from the logarithm
# of the ratio of the 2 values of p.
SHIFTS_OR_STRETCHES_X_LOG_DENSITY_RATIO_NOTE = (
    r"The expression equals $$\fn{p}(\tmp{y}) - \fn{p}(\param{r}),$$ " + _LOG_DENSITY_RATIO_FORM
)

# This is the note of every formula on how it computes u, the signed offset of x from the root.
OFFSET_FROM_ROOT_NOTE = (
    r"$\tmp{u}$ is computed from the exact sum of $\param{r}$ and $\c$, split into its rounded value and its rounding "
    r"error, so that it is not 0 on several floats of $\x$ around the root."
)

# These are the extra conditions, on top of `DENSITY_PARAM_CONDITIONS`, of a density whose support has an end.
SUPPORT_END_PARAM_CONDITIONS = (
    r"the interval lies inside the support of $\fn{p}$",
    r"no bound lies on an end of the support where $\fn{p}$ has a pole",
)

# This is the note of every formula that declares `ShiftsOrStretchesX`, on how c moves the density.
SHIFTS_OR_STRETCHES_X_NOTE = (
    r"Where a shift by $\c$ would move an end of the support toward the nearer bound of the interval, $\x$ is "
    r"stretched about that end instead, so no end comes closer to its bound than at $\c = 0$; either way, the root "
    r"lies at $\x = \param{r} + \c$."
)

# This is the note of every formula that declares `ShiftsOrStretchesX`, on how it computes y and u.
SHIFTS_OR_STRETCHES_X_OFFSET_NOTE = (
    r"$\tmp{u}$ is $\x - \c - \param{r}$ times the factor by which $\tmp{y}$ stretches $\x$; that factor is 1 where "
    r"$\c$ shifts $\x$. $\x - \c - \param{r}$ is computed from the exact sum of $\param{r}$ and $\c$, so that "
    r"$\tmp{u}$ is not 0 on several floats of $\x$ around the root. $\tmp{y}$ is computed from the distance of $\x$ "
    r"to the support's end, so that it keeps full precision next to that end."
)

# This is the note of every formula whose support has an end, on the values of p at the end and past it.
SUPPORT_END_NOTE = (
    r"At an end of its support, $\fn{p}$ takes its limit from inside the support, capped at $10^{100}$ where that "
    r"limit is a pole; past the end, $\fn{p}$ is 0."
)

# This is the note of every CDF formula that computes f with its distribution's CDF difference, the function that
# `make_cdf_difference` builds.
CDF_DIFFERENCE_NOTE = (
    r"Next to the root, $\fn{F}(\param{r} + \tmp{u}) - \fn{F}(\param{r})$ is computed as the integral of the density "
    r"$\fn{F}'$ from $\param{r}$ to $\param{r} + \tmp{u}$, by Gauss-Legendre quadrature, so that it keeps full "
    r"precision; further from the root, as the difference of 2 tail probabilities on the root's side: of $\fn{F}$ "
    r"where $\fn{F}(\param{r}) \le 1/2$, and of $1 - \fn{F}$ otherwise."
)

# These are the extra conditions, on top of `CDF_PARAM_CONDITIONS`, of a CDF whose support has an end.
CDF_SUPPORT_END_PARAM_CONDITIONS = (r"the interval lies inside the support of the distribution",)

# This is the note of every CDF formula whose support has an end, on the values of F past an end.
CDF_SUPPORT_END_NOTE = r"Past an end of its support, $\fn{F}$ is 0 below the support and 1 above it."
