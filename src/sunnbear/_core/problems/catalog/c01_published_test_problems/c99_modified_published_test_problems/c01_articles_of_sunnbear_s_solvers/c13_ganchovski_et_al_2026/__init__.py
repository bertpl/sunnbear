"""This category holds the modified versions of the formulas of Ganchovski et al. (2026)."""

from sunnbear._core.problems.core import FormulaCategory

from . import f04_function_f27, f05_function_f29, f11_function_f40, f19_function_f75, f21_function_f81


class ModifiedGanchovskiEtAl2026(FormulaCategory):
    """`ModifiedGanchovskiEtAl2026` holds the modified versions of the formulas of 1 publication.

    Its formulas modify those of category 1.1.13, `GanchovskiEtAl2026`, and come from the
    publication of `GanchovskiEtAl2026`.
    """

    number = (1, 99, 1, 13)
    name = "Ganchovski et al. (2026)"
    description = (
        "The test problems are modified versions of those that come from the article that improves the "
        "modified Anderson–Björck method."
    )
