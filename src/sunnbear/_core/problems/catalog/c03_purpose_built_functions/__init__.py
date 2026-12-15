"""This category holds formulas written for sunnbear, for test problems that other categories lack or hold few of."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_root_behavior, c02_function_behavior, c03_other_constructions


class PurposeBuiltFunctions(FormulaCategory):
    """`PurposeBuiltFunctions` is the top-level category of formulas written for sunnbear."""

    number = (3,)
    name = "Purpose-built functions"
    description = (
        "Functions written for sunnbear, for kinds of test problems that are missing or rare among the published test "
        "problems and the standard function families, such as a root whose 2 sides differ."
    )
    is_builtin_only = True
