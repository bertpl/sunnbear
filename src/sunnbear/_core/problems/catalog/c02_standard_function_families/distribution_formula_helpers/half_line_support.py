"""This module holds the LaTeX of the position ``y`` that the half-line formulas of the distributions share."""

# This is the LaTeX form of y, the position of x on the density's own axis: x stretched about the support's end 0 for
# c > 0, and shifted for c <= 0, as `domain_aware_position_and_offsets` computes it on a half-line.
HALF_LINE_POSITION_LATEX = (
    r"\begin{cases} \frac{\param{r}}{\param{r} + \c} \x & \text{for}\: \c > 0 \\ \x - \c & \text{for}\: \c \le 0 "
    r"\end{cases}"
)
