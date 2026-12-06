"""This module holds the parameters and the presentation texts that every density formula shares."""

from sunnbear._core.problems.core import FormulaParam

# These are the parameters of a density formula whose interval is `interval_around_root`; they follow its shape
# parameters.
ROOT_AND_DISTANCE_PARAMS = (
    FormulaParam("r", latex_symbol="r", meaning=r"The location of the root on the density's own x-axis, at $\c = 0$."),
    FormulaParam(
        "d1",
        latex_symbol="d_1",
        meaning=(
            r"The distance from the root to the lower bound, as a multiple of $|\param{r}|$, the root's distance to 0."
        ),
    ),
    FormulaParam(
        "d2",
        latex_symbol="d_2",
        meaning=(
            r"The distance from the root to the upper bound, as a multiple of $|\param{r}|$, the root's distance to 0."
        ),
    ),
)

# This is the LaTeX form of the interval of `interval_around_root`.
INTERVAL_AROUND_ROOT_LATEX = r"[\param{r} - \param{d1} |\param{r}|, \param{r} + \param{d2} |\param{r}|]"

# These are the conditions of `is_density_param_tuple_valid`, in the order in which it checks them.
DENSITY_PARAM_CONDITIONS = (
    r"$\param{d1} > 0$ and $\param{d2} > 0$",
    r"$\fn{p}(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root",
    r"$f$ has opposite signs at the 2 bounds at $\c = 0$, so that the interval leaves out the 2nd root, at the same "
    r"level on the density's other flank",
)

# This is the note of every formula that computes f from the logarithm of the ratio of the 2 values of p.
LOG_RATIO_NOTE = (
    r"The expression equals $$\fn{p}(\x - \c) - \fn{p}(\param{r}),$$ with $\tmp{D} = \ln(\fn{p}(\param{r} + "
    r"\tmp{u})) - \ln(\fn{p}(\param{r}))$ written in a form that keeps full precision next to the root, where "
    r"$\tmp{u}$ is small. Where $\tmp{D} > \ln(2)$, the 2 values of $\fn{p}$ differ by more than a factor 2, and they "
    r"are subtracted."
)

# This is the note of every formula on how it computes u, the signed offset of x from the root.
OFFSET_FROM_ROOT_NOTE = (
    r"$\tmp{u}$ is computed from the exact sum of $\param{r}$ and $\c$, split into its rounded value and its rounding "
    r"error, so that it is not 0 on several floats of $\x$ around the root."
)
