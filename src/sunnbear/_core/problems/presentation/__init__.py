r"""This package holds what a reader sees of a formula: its math in LaTeX, texts about it, and how it applies ``c``.

A formula's module declares a subclass of `FormulaPresentation` below the formula's class. The subclass names its
formula and declares:

- per parameter, a `ParamPresentation` with the parameter's symbol and meaning;
- the expression and the interval in LaTeX, and the definitions of the temporary variables and intermediate functions
  that the expression uses;
- a summary, notes and the conditions on the formula's parameters;
- how the formula's code applies ``c``, as an instance of a subclass of `EffectOfC`, which the `effect_of_c` package
  defines;
- for a formula from a publication, the formula's location in that publication (`location_in_publication`).

Defining the subclass registers it, and `FormulaPresentationRegistry.presentation_of` finds a formula's presentation. A
formula needs no presentation to build test problems: this package depends on `sunnbear._core.problems.core`, which
imports nothing from this package.

Every text is written in sunnbear's LaTeX notation, described below. `LatexTemplate` holds 1 text in that notation,
checks it, and lists the parameters, temporary variables and intermediate functions that the text names.

`FormulaPresentation` renders its math for a consumer, such as the website, as a `FormulaLatex` in 1 of 2 forms:

- **with symbols** (`FormulaPresentation.latex_with_symbols`): each placeholder ``\param{name}`` becomes its
  parameter's `latex_symbol`;
- **with values** (`FormulaPresentation.latex_with_values`): each placeholder becomes a test problem's value, spelled
  as the test problem's id spells it, with ``\cdot`` before a value that follows a number.

A `FormulaLatex` holds the formula's definitions as `DefinitionLatex` instances, in the order in which a reader sees
them (`FormulaPresentation.definitions_in_display_order`). They include the definitions of the shared functions, which
are functions that several formulas use.

`FormulaLatex.display` joins the line ``f(\x, \c) = …`` of the expression and the lines of the definitions into 1
aligned display, in either form.

`FormulaPresentation.param_descriptions` gives each parameter as a `ParamDescription`, with its meaning rendered.

A text is 1 of 2 kinds:

- **LaTeX math:** each side of a definition, the expression and the interval. The whole text is math, with no ``$``.
- **A text for a reader:** prose that marks its math as ``$…$`` inline and ``$$…$$`` for display, as mkdocs does. The
  texts for a reader are a presentation's summary, notes and parameter conditions, a parameter's meaning, a recipe's
  summary, a grid axis's values label and values summary, and a category's description. Such a text is always rendered
  with symbols (`FormulaPresentation.render_text_with_symbols`).

The LaTeX of both kinds uses this notation:

- **a placeholder per parameter,** ``\param{name}``, which `FormulaPresentation` replaces (`LatexTemplate.substitute`)
  before it hands the LaTeX out;
- **5 markers,** which stay in the LaTeX that `FormulaPresentation` hands out, so that a consumer can style each kind
  of symbol:
  - ``\x``, the variable;
  - ``\c``, the parameter ``c``;
  - ``\tmp{…}``, a temporary variable, such as ``\tmp{u}`` or ``\tmp{t_1}``;
  - ``\fn{…}``, an intermediate function, such as ``\fn{g}(\x)``;
  - ``\prm{name}{…}``, which wraps the symbol or the value that replaced a placeholder; its 1st argument is the
    parameter's name, such as ``c_scale``, so that a consumer can tell which parameter each replacement belongs to,
    even where 2 parameters have the same value;
- **a command per shared function,** such as ``\splitslope{…}{…}{…}``, for a function that several formulas use. Like
  the markers, the command stays in the LaTeX. A `SharedFunctionPresentation` declares its KaTeX macro, its definition,
  its texts for a reader and its `SharedFunctionGroup`, and `SharedFunctionPresentationRegistry` finds that declaration
  by the command.

A consumer that renders the LaTeX defines each marker as a macro, such as one that colors its last argument.
`PLAIN_MARKER_MACROS` holds plain definitions, in the form of the ``macros`` option of KaTeX, so that a consumer that
does not style the markers can still render the LaTeX.

The macro of a shared function's command is the `katex_macro` of its declaration.

``\c`` already exists in LaTeX as the cedilla accent, so the consumer's definition replaces it. A consumer that defines
no markers fails on ``\x``, which every formula's expression uses.
"""

from .definition_latex import DefinitionLatex
from .effect_of_c import (
    CurveShiftsPerUnitOfC,
    EffectOfC,
    OtherEffectOfC,
    ScalesX,
    ShiftsOrStretchesX,
    ShiftsSinePhase,
    ShiftsXOrY,
)
from .formula_latex import FormulaLatex
from .formula_presentation import FormulaPresentation
from .latex_template import PLAIN_MARKER_MACROS, LatexTemplate
from .param_description import ParamDescription
from .param_presentation import ParamPresentation
from .registry import FormulaPresentationRegistry, SharedFunctionPresentationRegistry
from .shared_function_group import SharedFunctionGroup
from .shared_function_presentation import SharedFunctionPresentation
