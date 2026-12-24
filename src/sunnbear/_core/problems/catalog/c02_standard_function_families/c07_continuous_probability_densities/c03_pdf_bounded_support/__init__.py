"""This category holds the probability densities whose support is bounded, or which are periodic.

A density with 2 support ends, on ``[0, upper end]``:

- takes the root at ``0 < r < upper end``;
- has its lower bound ``d1*r`` below the root and its upper bound ``d2*(upper end - r)`` above it, so ``d1 = 1`` puts
  the lower bound on the lower end and ``d2 = 1`` puts the upper bound on the upper end;
- admits a bound on an end only where the density has no pole at that end.

``c`` shifts the density, but where the shift would move an end of the support toward the nearer bound of the
interval, the formulas stretch x about that end instead (`ShiftsOrStretchesX`).

A periodic density has no ends, and ``c`` shifts it along x (`ShiftsXOrY`). Its mode lies at 0 and its root on the
falling flank, at ``0 < r < pi``. Its interval is ``[r - d1*r, r + d2*r]``, as for a density on the whole line, and
spans less than 1 period.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_beta_density,
    f02_von_mises_density,
    f03_logit_normal_density,
    f04_irwin_hall_density,
    f05_wrapped_cauchy_density,
)


class BoundedSupportPDFs(FormulaCategory):
    """`BoundedSupportPDFs` is the category of the probability densities with a bounded support or a period."""

    number = (2, 7, 3)
    name = "PDF - bounded support"
    description = (
        "Densities defined on a bounded support, with the lower bound on the support's lower end or inside the "
        "support, and periodic densities, with the interval before or past the mode."
    )
