"""A presentation checks its declarations against its formula at class definition, and renders its LaTeX and texts."""

import pytest

from sunnbear._core.problems.core import Formula, ParamAxis, ParamProductGrid, ParamRecipe
from sunnbear._core.problems.presentation import (
    FormulaLatex,
    FormulaPresentation,
    FormulaPresentationRegistry,
    ParamDescription,
    ParamPresentation,
    SharedFunctionPresentationRegistry,
)
from tests.problems.helpers.example_formulas import ExampleCubic
from tests.problems.helpers.presentations import build_shared_function_presentation, define_presentation


@pytest.fixture
def line_cls(isolated_formula_registry) -> type[Formula]:
    """Define and return a formula of the 2 parameters ``m`` and ``b``, without a presentation."""

    class LineOnInterval(Formula):
        number = (99, 990)
        name = "Line on interval"
        param_names = ("m", "b")
        jit = False

        @staticmethod
        def parametrized_fun(x: float, c: float, m: float, b: float) -> float:
            """Return the line ``m*x - c``."""
            return m * x - c

        def interval_bounds(self, m: float, b: float) -> tuple[float, float]:
            """Return the interval ``[-b, b]``."""
            return (-b, b)

        def recipes(self) -> tuple[ParamRecipe, ...]:
            """Return 1 grid over ``m`` and ``b``."""
            return (ParamProductGrid(axes=(ParamAxis("m", -1.0, 1.0, 1.0), ParamAxis("b", 1.0, 2.0, 1.0))),)

    return LineOnInterval


_LINE_EXPRESSION = r"\param{m} \x - \c"
_LINE_INTERVAL = r"[-\param{b}, \param{b}]"


# ==================================================================================================
#  Registration
# ==================================================================================================
def test_defining_a_presentation_registers_it_for_its_formula(line_cls):
    """The registry finds a formula's presentation once its class is defined, and None before."""
    # --- arrange ----------------------
    formula = line_cls()
    presentation_before = FormulaPresentationRegistry.presentation_of(formula)

    # --- act --------------------------
    presentation_cls = define_presentation(line_cls, expression=_LINE_EXPRESSION, interval=_LINE_INTERVAL)

    # --- assert -----------------------
    assert presentation_before is None
    assert isinstance(FormulaPresentationRegistry.presentation_of(formula), presentation_cls)
    assert presentation_cls.formula_cls is line_cls


def test_a_formula_has_1_presentation(line_cls):
    """A second presentation of the same formula is rejected."""
    # --- arrange ----------------------
    define_presentation(line_cls, expression=_LINE_EXPRESSION, interval=_LINE_INTERVAL)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="has 2 presentations"):
        define_presentation(line_cls, expression=_LINE_EXPRESSION, interval=_LINE_INTERVAL)


# ==================================================================================================
#  Required declarations and parameters
# ==================================================================================================
def test_a_presentation_declares_each_required_text(line_cls):
    """A presentation that leaves out `expression`, `interval`, `summary` or `effect_of_c` is rejected."""
    # --- arrange ----------------------
    class_attributes = {"expression": _LINE_EXPRESSION, "interval": _LINE_INTERVAL}

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"does not declare \['summary', 'effect_of_c'\]"):
        type("LinePresentation", (FormulaPresentation,), class_attributes, formula=line_cls)


def test_required_declarations_are_the_class_attributes_without_a_default():
    """`_REQUIRED_DECLARATIONS` names each class attribute of `FormulaPresentation` without a default, except
    `formula_cls`."""
    # --- arrange / act ----------------
    without_default = {name for name in FormulaPresentation.__annotations__ if not hasattr(FormulaPresentation, name)}

    # --- assert -----------------------
    assert set(FormulaPresentation._REQUIRED_DECLARATIONS) == without_default - {"formula_cls"}


@pytest.mark.parametrize(
    "params",
    [
        (),
        (ParamPresentation("m", latex_symbol="m"),),
        (ParamPresentation("b", latex_symbol="b"), ParamPresentation("m", latex_symbol="m")),
    ],
)
def test_a_presentation_presents_each_parameter_in_order(line_cls, params):
    """A presentation whose `param_presentations` are not its formula's parameters, in order, is rejected."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"presents the parameters .* declares \['m', 'b'\]"):
        define_presentation(line_cls, param_presentations=params, expression=_LINE_EXPRESSION, interval=_LINE_INTERVAL)


@pytest.mark.parametrize(
    "expression, interval, meaning, message",
    [
        (r"\param{m} \x - \param{w} \c", _LINE_INTERVAL, None, r"undeclared parameters \['w'\]"),
        (_LINE_EXPRESSION, "[-1, 1]", None, r"leaves the parameters \['b'\] out"),
        (_LINE_EXPRESSION, _LINE_INTERVAL, r"the slope, as $\param{s}$", r"undeclared parameters \['s'\]"),
    ],
)
def test_presentation_must_name_exactly_the_parameters(line_cls, expression, interval, meaning, message):
    """A presentation names only declared parameters, each in its definitions, expression or interval."""
    # --- arrange ----------------------
    params = (ParamPresentation("m", latex_symbol="m", meaning=meaning), ParamPresentation("b", latex_symbol="b"))

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        define_presentation(line_cls, param_presentations=params, expression=expression, interval=interval)


# ==================================================================================================
#  Definitions
# ==================================================================================================
@pytest.mark.parametrize(
    "definitions, expression, message",
    [
        (((r"\x - \c", r"\x"),), r"\x", "exactly 1 name"),  # the left side defines nothing
        (((r"\tmp{u} \tmp{v}", r"\x"),), r"\tmp{u} \tmp{v}", "exactly 1 name"),  # the left side defines 2 names
        (((r"\tmp{v}", r"\tmp{u}"), (r"\tmp{u}", r"\x")), r"\tmp{v}", "no earlier definition"),  # v uses u too early
        (((r"\tmp{u}", r"\x"), (r"\tmp{u}", r"\c")), r"\tmp{u}", "an earlier line defines"),  # u is defined twice
        (((r"\tmp{u}", r"\x"),), r"\x - \c", "never used"),
        ((), r"\tmp{u} - \c", "no earlier definition"),  # u is used and never defined
        (((r"\tmp{g}", r"\x"),), r"\fn{g}(\x)", "no earlier definition"),  # g is a function, not a temporary variable
    ],
)
def test_invalid_definitions_are_rejected(line_cls, definitions, expression, message):
    """A presentation whose definitions do not define each name once, before its use, is rejected when it is defined."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        define_presentation(line_cls, definitions=definitions, expression=expression, interval=_LINE_INTERVAL)


@pytest.mark.parametrize(
    "texts, message",
    [
        ({"notes": (r"Here $\tmp{u}$ is undefined.",)}, "no earlier definition"),  # the note names an undefined name
        ({"summary": r"A function of $\param{}$."}, "no well-formed argument"),  # the summary breaks the notation
        ({"param_conditions": (r"$\tmp{u} > 0$",)}, "no earlier definition"),  # the condition names an undefined name
    ],
)
def test_invalid_text_is_rejected(line_cls, texts, message):
    """A text for a reader that names an undefined name, or breaks sunnbear's LaTeX notation, is rejected."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        define_presentation(line_cls, expression=_LINE_EXPRESSION, interval=_LINE_INTERVAL, **texts)


# ==================================================================================================
#  Rendering
# ==================================================================================================
def test_latex_with_symbols_and_with_values(line_cls):
    """The formula's math renders with the symbols, or with a test problem's values, substituted and not simplified."""
    # --- arrange ----------------------
    presentation_cls = define_presentation(
        line_cls,
        param_presentations=(ParamPresentation("m", latex_symbol=r"\mu"), ParamPresentation("b", latex_symbol="b")),
        definitions=((r"\tmp{u}", r"(1 - \param{m}) \x"),),
        expression=r"\tmp{u} - \c",
        interval=_LINE_INTERVAL,
    )
    presentation = presentation_cls()

    # --- act --------------------------
    with_symbols = presentation.latex_with_symbols
    with_values = presentation.latex_with_values((-1.0, 2.0))

    # --- assert -----------------------
    assert with_symbols == FormulaLatex(
        definitions=((r"\tmp{u}", r"(1 - \prm{m}{\mu}) \x"),),
        expression=r"\tmp{u} - \c",
        interval=r"[-\prm{b}{b}, \prm{b}{b}]",
    )
    assert with_values == FormulaLatex(
        definitions=((r"\tmp{u}", r"(1 - \prm{m}{(-1)}) \x"),),
        expression=r"\tmp{u} - \c",
        interval=r"[-\prm{b}{2}, \prm{b}{2}]",
    )


def test_latex_with_values_needs_1_value_per_parameter(line_cls):
    """Rendering with values fails for a parameter tuple of another length than the formula's."""
    # --- arrange ----------------------
    presentation = define_presentation(line_cls, expression=_LINE_EXPRESSION, interval=_LINE_INTERVAL)()

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="zip"):
        presentation.latex_with_values((1.0,))


@pytest.mark.parametrize(
    "param_values, expected",
    [
        (None, r"\begin{aligned} \tmp{u} &= \prm{m}{m} \x \\ f(\x, \c) &= \tmp{u} - \c \end{aligned}"),
        ((0.5, 1.0), r"\begin{aligned} \tmp{u} &= \prm{m}{0.5} \x \\ f(\x, \c) &= \tmp{u} - \c \end{aligned}"),
    ],
)
def test_display_with_definitions(line_cls, param_values, expected):
    """With definitions, the display aligns 1 line per definition and the line of ``f(x, c)`` at their ``=``."""
    # --- arrange ----------------------
    presentation = define_presentation(
        line_cls,
        definitions=((r"\tmp{u}", r"\param{m} \x"),),
        expression=r"\tmp{u} - \c",
        interval=_LINE_INTERVAL,
    )()

    # --- act --------------------------
    if param_values is None:
        latex = presentation.latex_with_symbols
    else:
        latex = presentation.latex_with_values(param_values)

    # --- assert -----------------------
    assert latex.display == expected


def test_display_without_definitions():
    """Without definitions, the display is the 1 line ``f(x, c) = …``."""
    # --- arrange ----------------------
    presentation = FormulaPresentationRegistry.presentation_of(ExampleCubic())

    # --- act / assert -----------------
    assert presentation.latex_with_values((0.4,)).display == r"f(\x, \c) = \x^3 - \prm{p1}{0.4} \x - \c"


def test_render_text_with_symbols_renders_a_text_that_the_presentation_does_not_hold():
    """A text for a reader, such as a recipe's summary, renders with the symbols of the formula's parameters."""
    # --- arrange ----------------------
    presentation = FormulaPresentationRegistry.presentation_of(ExampleCubic())

    # --- act / assert -----------------
    assert presentation.render_text_with_symbols(r"The sweep of $\param{p1}$.") == r"The sweep of $\prm{p1}{p_1}$."


def test_param_descriptions_hold_the_rendered_meanings(line_cls):
    """Each parameter's description holds its name, its symbol, and its meaning rendered with symbols, or None."""
    # --- arrange ----------------------
    params = (
        ParamPresentation("m", latex_symbol=r"\mu", meaning=r"The slope, at most $\param{b}$."),
        ParamPresentation("b", latex_symbol="b"),
    )
    presentation = define_presentation(
        line_cls, param_presentations=params, expression=_LINE_EXPRESSION, interval=_LINE_INTERVAL
    )()

    # --- act / assert -----------------
    assert presentation.param_descriptions == (
        ParamDescription(name="m", latex_symbol=r"\mu", meaning=r"The slope, at most $\prm{b}{b}$."),
        ParamDescription(name="b", latex_symbol="b", meaning=None),
    )


# ==================================================================================================
#  Texts for a reader
# ==================================================================================================
def test_texts_for_a_reader_hold_the_meanings_summary_notes_and_parameter_conditions(line_cls):
    """The texts for a reader are the meanings, then the summary, the notes and the parameter conditions."""
    # --- arrange ----------------------
    presentation = define_presentation(
        line_cls,
        param_presentations=(
            ParamPresentation("m", latex_symbol="m", meaning="The slope."),
            ParamPresentation("b", latex_symbol="b"),
        ),
        expression=_LINE_EXPRESSION,
        interval=_LINE_INTERVAL,
        summary="A line.",
        notes=("A note.",),
        param_conditions=(r"$\param{b} > 0$", r"$\param{m} \ne 0$"),
    )()

    # --- act --------------------------
    texts = presentation.texts_for_a_reader()

    # --- assert -----------------------
    assert texts == ("The slope.", "A line.", "A note.", r"$\param{b} > 0$", r"$\param{m} \ne 0$")


# ==================================================================================================
#  Shared functions
# ==================================================================================================
def test_a_presentation_lists_the_shared_functions_of_its_math_and_adds_their_notes(line_cls):
    """A presentation lists each shared function of its math once, in the order of first use, and adds each one's note
    after the formula's own notes. A shared function whose command appears only in a text for a
    reader is not listed."""
    # --- arrange ----------------------
    halved, doubled, unused = (
        build_shared_function_presentation(command=rf"\{name}", note=note)
        for name, note in (("halved", r"Halved for $\x$."), ("doubled", None), ("unused", "Never shown."))
    )
    for shared_function in (doubled, halved, unused):
        SharedFunctionPresentationRegistry.register_presentation(shared_function)

    # --- act --------------------------
    define_presentation(
        line_cls,
        definitions=((r"\tmp{u}", r"\halved{\x}"),),
        expression=r"\param{m} \doubled{\tmp{u}} - \halved{\c}",
        interval=_LINE_INTERVAL,
        notes=(r"The slope is $\param{m}$, with no need for $\unused{\x}$.",),
    )

    # --- assert -----------------------
    presentation = FormulaPresentationRegistry.presentation_of(line_cls())
    assert presentation.shared_function_presentations == (halved, doubled)
    assert presentation.rendered_notes == (
        r"The slope is $\prm{m}{m}$, with no need for $\unused{\x}$.",
        r"Halved for $\x$.",
    )
    assert presentation.latex_with_symbols.expression == r"\prm{m}{m} \doubled{\tmp{u}} - \halved{\c}"


@pytest.mark.parametrize(
    "texts",
    [
        pytest.param({"expression": r"\param{m} \doubled - \c"}, id="missing_argument"),
        pytest.param({"expression": r"\param{m} \doubled{\x}{2} - \c"}, id="surplus_argument"),
        pytest.param({"expression": _LINE_EXPRESSION, "notes": (r"A note on $\doubled$.",)}, id="in_a_note"),
    ],
)
def test_a_shared_function_takes_each_of_its_arguments(line_cls, texts):
    """A text that gives a shared function's command more or fewer arguments than the function has is rejected."""
    # --- arrange ----------------------
    SharedFunctionPresentationRegistry.register_presentation(build_shared_function_presentation())

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="takes 1 arguments in braces"):
        define_presentation(line_cls, interval=_LINE_INTERVAL, **texts)
