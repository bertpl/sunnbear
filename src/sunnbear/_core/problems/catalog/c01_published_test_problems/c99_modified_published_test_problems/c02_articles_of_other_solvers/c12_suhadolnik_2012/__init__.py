"""This category holds the modified versions of the formulas of Suhadolnik (2012)."""

from sunnbear._core.problems.core import FormulaCategory

from . import f06_function_9


class ModifiedSuhadolnik2012(FormulaCategory):
    """`ModifiedSuhadolnik2012` holds the modified versions of the formulas of 1 publication.

    Its formulas modify those of category 1.2.12, `Suhadolnik2012`, and come from the publication of `Suhadolnik2012`.
    """

    number = (1, 99, 2, 12)
    name = "Suhadolnik (2012)"
    description = (
        "The test problems are modified versions of those that come from the article that introduces combined "
        "bracketing methods."
    )
