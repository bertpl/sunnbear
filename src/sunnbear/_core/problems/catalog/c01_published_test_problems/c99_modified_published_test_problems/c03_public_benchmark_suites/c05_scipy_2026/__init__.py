"""This category holds the modified versions of the formulas of SciPy (2026)."""

from sunnbear._core.problems.core import FormulaCategory

from . import f07_function_aps13_f


class ModifiedScipy2026(FormulaCategory):
    """`ModifiedScipy2026` holds the modified versions of the formulas of 1 publication.

    Its formulas modify those of category 1.3.5, `Scipy2026`, and come from the publication of `Scipy2026`.
    """

    number = (1, 99, 3, 5)
    name = "SciPy (2026)"
    description = (
        "The test problems are modified versions of those that come from the module of test problems for SciPy's "
        "root finders, release 1.18.1."
    )
