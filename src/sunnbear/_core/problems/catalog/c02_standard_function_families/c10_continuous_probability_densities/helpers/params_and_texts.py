"""This module holds the parameters and the texts for a reader that every density formula shares."""

from sunnbear._core.problems.core import FormulaParam

# Every density formula's parameters end with these 3, after its shape parameters.
ROOT_AND_BOUND_PARAMS = (
    FormulaParam("r", latex_symbol="r", meaning=r"The location of the root on the density's own x-axis, at $\c = 0$."),
    FormulaParam("a", latex_symbol="a"),
    FormulaParam("b", latex_symbol="b"),
)

# The conditions that `is_density_param_tuple_valid` checks, in the order in which it checks them.
DENSITY_PARAM_CONDITIONS = (
    r"$\param{a} < \param{r} < \param{b}$",
    r"$\fn{p}(\param{r}) \ge 2^{-1000}$, so that $f$ stays nonzero on both sides of the root",
    r"$f(\param{a}, 0)$ and $f(\param{b}, 0)$ have opposite signs, so that the interval leaves out the 2nd root, at "
    r"the same level on the density's other flank",
)

# The note of every formula that computes f from the logarithm of the ratio of the 2 values of p.
LOG_RATIO_NOTE = (
    r"The expression equals $$\fn{p}(\x - \c) - \fn{p}(\param{r}),$$ with $\tmp{D} = \ln(\fn{p}(\param{r} + "
    r"\tmp{u})) - \ln(\fn{p}(\param{r}))$ written in a form that keeps full precision next to the root, where "
    r"$\tmp{u}$ is small. Where $\tmp{D} > \ln(2)$, the 2 values of $\fn{p}$ differ by more than a factor 2, and they "
    r"are subtracted."
)

# The note of every formula on how it computes u, the distance of x from the root.
DISTANCE_FROM_ROOT_NOTE = (
    r"$\tmp{u}$ is computed from the exact sum of $\param{r}$ and $\c$, split into its rounded value and its rounding "
    r"error, so that it is not 0 on several floats of $\x$ around the root."
)
