"""This category holds formulas written for sunnbear, for kinds of test problems that the other categories lack."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_root_behavior


class PurposeBuiltFunctions(FormulaCategory):
    """`PurposeBuiltFunctions` is the top-level category of formulas written for sunnbear."""

    number = (3,)
    name = "Purpose-built functions"
    description = (
        "Functions written for sunnbear, for kinds of test problems that the published test problems and the standard "
        "function families lack or hold few of, such as a root whose 2 sides differ."
    )
    is_builtin_only = True
