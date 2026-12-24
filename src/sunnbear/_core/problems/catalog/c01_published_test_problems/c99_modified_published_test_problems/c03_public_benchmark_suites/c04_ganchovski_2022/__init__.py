"""This category holds the modified versions of the formulas of Ganchovski (2022)."""

from sunnbear._core.problems.core import FormulaCategory

from . import f04_function_f27, f06_function_f29, f14_function_f40


class ModifiedGanchovski2022(FormulaCategory):
    """`ModifiedGanchovski2022` holds the modified versions of the formulas of 1 publication.

    Its formulas modify those of category 1.3.4, `Ganchovski2022`, and come from the publication of `Ganchovski2022`.
    """

    number = (1, 99, 3, 4)
    name = "Ganchovski (2022)"
    description = (
        "The test problems are modified versions of those that come from the version of 2022 of Root-finding Test "
        "Functions, a collection of 62 functions that the version of 2026 extends."
    )
