r"""This module holds the tests' helpers for presentations: `define_presentation`, `presentation_of_shipped_formula`."""

from sunnbear._core.problems.core import Formula
from sunnbear._core.problems.presentation import (
    FormulaPresentation,
    FormulaPresentationRegistry,
    ParamPresentation,
    ShiftsXOrY,
)


def define_presentation(formula_cls: type[Formula], **declarations: object) -> type[FormulaPresentation]:
    r"""Define, register and return a presentation of `formula_cls`.

    A declaration that the test leaves out gets a default, so that a test states only what it is about:

    - `param_presentations`: 1 `ParamPresentation` per parameter, with the parameter's name as its symbol;
    - `expression`: ``\x - \c`` plus the placeholder of each parameter, so that the math names every parameter;
    - `interval`: ``[-1, 1]``;
    - `summary`: "A formula of a test.";
    - `effect_of_c`: a shift along y by ``-c``.

    Args:
        formula_cls: The class of the presented formula.
        **declarations: The class attributes of the presentation that the test sets.
    """
    placeholders = "".join(rf" + \param{{{name}}}" for name in formula_cls.param_names)
    defaults = {
        "param_presentations": tuple(ParamPresentation(name, latex_symbol=name) for name in formula_cls.param_names),
        "expression": rf"\x - \c{placeholders}",
        "interval": "[-1, 1]",
        "summary": "A formula of a test.",
        "effect_of_c": ShiftsXOrY(y_shift_per_unit_of_c=-1.0),
    }
    return type(
        f"{formula_cls.__name__}Presentation", (FormulaPresentation,), defaults | declarations, formula=formula_cls
    )


def presentation_of_shipped_formula(formula: Formula) -> FormulaPresentation:
    """Return the presentation of a shipped formula, each of which has one."""
    presentation = FormulaPresentationRegistry.presentation_of(formula)
    assert presentation is not None, formula.label
    return presentation
