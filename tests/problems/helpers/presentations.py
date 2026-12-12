r"""`define_presentation` defines the presentation of a test's formula, with defaults for what the test leaves out."""

from sunnbear._core.problems.core import Formula
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


def define_presentation(formula_cls: type[Formula], **declarations: object) -> type[FormulaPresentation]:
    r"""Define, register and return a presentation of `formula_cls`.

    A declaration that the test leaves out gets a default, so that a test states only what it is about:

    - `params`: 1 `ParamPresentation` per parameter, with the parameter's name as its symbol;
    - `expression`: ``\x - \c`` plus the placeholder of each parameter, so that the math names every parameter;
    - `interval`: ``[-1, 1]``;
    - `summary`: "A formula of a test.";
    - `effect_of_c`: a shift along y by ``-c``.

    Args:
        formula_cls: The class of the formula that the presentation belongs to.
        **declarations: The class attributes of the presentation that the test sets.
    """
    placeholders = "".join(rf" + \param{{{name}}}" for name in formula_cls.param_names)
    defaults = {
        "params": tuple(ParamPresentation(name, latex_symbol=name) for name in formula_cls.param_names),
        "expression": rf"\x - \c{placeholders}",
        "interval": "[-1, 1]",
        "summary": "A formula of a test.",
        "effect_of_c": ShiftsXOrY(y_shift_per_unit_of_c=-1.0),
    }
    return type(
        f"{formula_cls.__name__}Presentation", (FormulaPresentation,), defaults | declarations, formula=formula_cls
    )
