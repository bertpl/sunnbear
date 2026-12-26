"""This category holds the modified versions of the formulas of Cadenas (2026)."""

from sunnbear._core.problems.core import FormulaCategory

from . import f04_benchmark_4


class ModifiedCadenas2026(FormulaCategory):
    """`ModifiedCadenas2026` holds the modified versions of the formulas of 1 publication.

    Its formulas modify those of category 1.3.7, `Cadenas2026`, and come from the publication of `Cadenas2026`.
    """

    number = (1, 99, 3, 7)
    name = "Cadenas (2026)"
    description = (
        "The test problems are modified versions of those that come from the code of the Bézier shuttle, a "
        "method that accelerates Brent's method."
    )
