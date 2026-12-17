"""`FormulaPresentation` declares what a reader sees of a formula; the package's docstring describes its notation."""

from collections.abc import Callable
from dataclasses import replace
from typing import ClassVar

from sunnbear._core.problems.core import Formula, ParamNotation

from .definition_latex import DefinitionLatex
from .effect_of_c import CurveShiftsPerUnitOfC, EffectOfC
from .formula_latex import FormulaLatex
from .latex_template import LatexTemplate
from .param_description import ParamDescription
from .param_presentation import ParamPresentation
from .registry import FormulaPresentationRegistry, SharedFunctionPresentationRegistry
from .shared_function_presentation import SharedFunctionPresentation


# ==================================================================================================
#  FormulaPresentation
# ==================================================================================================
class FormulaPresentation:
    r"""`FormulaPresentation` declares what a reader sees of 1 formula, and renders it.

    A subclass names its formula with the class keyword ``formula``, and declares that formula's presentation.
    Defining the subclass registers an instance of
    it with `FormulaPresentationRegistry`, whose `presentation_of` returns that instance for the formula::

        class OddPowerPresentation(FormulaPresentation, formula=OddPower):
            param_presentations = (ParamPresentation("p", latex_symbol="p"),)
            expression = r"\x^{\param{p}} - \c"
            interval = "[-2, 2]"
            summary = "An odd power, with 1 root."
            effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=-1.0)

    A subclass must declare each of these class attributes, and the others are optional:

    - `param_presentations`, for a formula with parameters;
    - `expression`;
    - `interval`;
    - `summary`;
    - `effect_of_c`.

    An expression that uses temporary variables or intermediate functions lists them in `definitions`.
    `FormulaLatex.display` joins the expression and the definitions into 1 aligned display, so no text contains the
    ``\\`` or ``&`` that separate and align those lines; an environment inside a text, such as ``cases``, keeps its
    own.

    Each class attribute that holds a text holds 1 of the 2 kinds of text that the package's docstring defines:

    - **LaTeX math, with no ``$``:** each side of `definitions`, `expression` and `interval`;
    - **texts for a reader, with their math as ``$…$`` inline and ``$$…$$`` for display:** `summary`, `notes` and
      `param_conditions`.

    Class attributes:
        formula_cls: The class of the presented formula, taken from the class keyword ``formula``.
        param_presentations: What a reader sees of each parameter (`ParamPresentation`), 1 per parameter of the
            formula, in the
            order of `Formula.param_names`. Empty for a formula without parameters.
        expression: The right side of ``f(x, c) = …``, as the formula's code computes it, including the conditions
            under which the code returns a fixed value. It may span several lines, such as a ``cases`` environment.
        interval: The interval that `Formula.interval_bounds` returns, in LaTeX, such as
            ``r"[-\param{b}, \param{b}]"``.
        summary: Briefly, what the formula is, or what makes it an interesting test problem, such as "Oscillatory
            function with many roots".

            A summary holds at every value of ``c`` that the benchmark samples, so it states nothing that depends on
            how far ``c`` moves the function.

            The benchmark samples ``c`` only within each test problem's c-range, over which ``f`` keeps its sign at
            both bounds. An odd-order root or pole changes the sign of ``f``, so it can cross a bound only while a
            second one crosses the same bound.

            A summary may say how many odd-order roots lie on the interval, or that an odd-order pole lies just
            outside it, as long as no 2 odd-order roots or poles cross a bound together. Beyond that:

            - a part of the expression is written with the expression's own symbols, such as the ``\tmp{u}`` of its
              definitions, which holds the shift by ``\c``;
            - a position is given relative to the root or another feature of the function, because ``c`` moves the
              root and that feature together, such as "2 bands next to the root"; where an absolute position reads
              better, it is an exact equation in ``\x`` and ``\c``, such as "$\x = 20 \c$", never in a symbol of the
              definitions such as ``\tmp{u}``;
            - a claim about the interval is qualitative, such as "a pole just below the lower bound". A summary
              gives:

              - no distance to a bound;
              - no value at a bound;
              - no position inside or outside the interval for a feature other than an odd-order root or pole, such
                as an extremum, because ``c`` can move that feature across a bound.
        effect_of_c: How the formula's code applies ``c``, as an instance of a subclass of `EffectOfC`.
        definitions: The temporary variables and intermediate functions that the expression uses, in the order in which
            the formula's code computes them, which is not the order in which a reader sees them
            (`definitions_in_display_order`). Each is a pair of its left side and its right side, such as
            ``(r"\tmp{u}", r"\x - \c")`` or ``(r"\fn{g}(\x)", r"\sinh \x")``. A left side defines exactly 1 name, with
            1 ``\tmp{…}`` or ``\fn{…}`` marker. Empty by default.
        notes: Paragraphs for a reader, such as a note that gives the original expression as display math when the
            formula's code computes an equivalent form of it. The note of a shared function is not repeated here,
            because `rendered_notes` adds it. Empty by default.
        param_conditions: The conditions on the formula's parameters that `Formula.is_param_tuple_valid` checks, 1
            text per independent condition, such as "$\param{p}$ is an even integer of at least 2". A condition that
            joins several parameters is 1 text, and a text writes each constant of the formula's code as its numeric
            value, not as the constant's name in the code. Empty by default.
        location_in_publication: Where the formula appears in its publication, such as "Table I, problem 12", or None
            (default) for a formula that no publication gives. `FormulaRegistry.publication_of` returns the
            publication itself.
    """

    formula_cls: ClassVar[type[Formula]]
    param_presentations: ClassVar[tuple[ParamPresentation, ...]] = ()
    expression: ClassVar[str]
    interval: ClassVar[str]
    summary: ClassVar[str]
    effect_of_c: ClassVar[EffectOfC]
    definitions: ClassVar[tuple[tuple[str, str], ...]] = ()
    notes: ClassVar[tuple[str, ...]] = ()
    param_conditions: ClassVar[tuple[str, ...]] = ()
    location_in_publication: ClassVar[str | None] = None

    _REQUIRED_DECLARATIONS: ClassVar[tuple[str, ...]] = ("expression", "interval", "summary", "effect_of_c")

    def __init_subclass__(cls, *, formula: type[Formula], **kwargs: object) -> None:
        """Validate the subclass against its formula and register it with `FormulaPresentationRegistry`.

        Args:
            formula: The class of the formula that the subclass presents.
            **kwargs: The other class keywords, which are passed on to `super().__init_subclass__`.

        Raises:
            ValueError: If any of these holds:

                - the subclass leaves out a required declaration;
                - `param_presentations` does not hold 1 `ParamPresentation` per parameter of the formula, in order;
                - a text breaks sunnbear's LaTeX notation (`LatexTemplate`);
                - a left side of `definitions` does not define exactly 1 name, or a name is defined twice, used before
                  its definition, or defined and never used;
                - a text names a parameter that the formula does not declare, or a parameter appears in none of the
                  definitions, the expression and the interval;
                - a text gives a shared function's command more or fewer arguments than the function has;
                - `effect_of_c` names a parameter that the formula does not declare
                  (`EffectOfC.validate_against_param_names`);
                - the formula already has a presentation.
        """
        super().__init_subclass__(**kwargs)
        cls.formula_cls = formula
        cls._validate_required_declarations()
        cls._validate_param_presentations()
        cls._validate_definitions()
        cls._validate_placeholders()
        cls._validate_shared_function_arguments()
        cls.effect_of_c.validate_against_param_names(formula.param_names)
        FormulaPresentationRegistry.register_presentation(cls)

    # --------------------------------------------------------------------------
    #  Rendered LaTeX and texts
    # --------------------------------------------------------------------------
    @property
    def latex_with_symbols(self) -> FormulaLatex:
        r"""Return the formula's math with each placeholder replaced by its parameter's symbol.

        Each symbol is wrapped in ``\prm{name}{…}`` (`LatexTemplate.substitute`).
        """
        return self._build_formula_latex(self.render_text_with_symbols)

    def latex_with_values(self, param_values: tuple[float, ...]) -> FormulaLatex:
        r"""Return the formula's math with each placeholder replaced by a test problem's value.

        Each value is spelled as the test problem's id spells it, written in LaTeX
        (`ParamNotation.spell_value_in_latex`), and wrapped in ``\prm{name}{…}``. The values are substituted, not
        simplified: ``1 - \param{m}`` at ``m = 0.5`` gives ``1 - \prm{m}{0.5}``.

        A value that follows a number gets ``\cdot`` before it, so that the value does not read as part of the number
        before it; `LatexTemplate.substitute_values` states which texts count as a number. ``2 \param{n}`` at ``n = 4``
        gives ``2 \cdot \prm{n}{4}``.

        Args:
            param_values: The test problem's parameter values, in the order of `Formula.param_names`.

        Raises:
            ValueError: If `param_values` does not hold 1 value per parameter, or if a value has no spelling
                (`ParamNotation.spell_value_in_latex`).
        """
        values_by_name = dict(zip(self.formula_cls.param_names, param_values, strict=True))
        latex_by_name = {name: ParamNotation.spell_value_in_latex(value) for name, value in values_by_name.items()}
        return self._build_formula_latex(lambda text: LatexTemplate(text).substitute_values(latex_by_name))

    def render_text_with_symbols(self, text: str) -> str:
        r"""Return `text`, in sunnbear's LaTeX notation, with each placeholder replaced by its parameter's symbol.

        Each symbol is wrapped in ``\prm{name}{…}`` (`LatexTemplate.substitute`). A text for a reader is always
        rendered with symbols; the method also renders a text that the presentation does not hold, such as the summary
        of a recipe of the formula.

        Raises:
            ValueError: If `text` breaks sunnbear's LaTeX notation (`LatexTemplate`), or names a parameter that the
                formula does not declare.
        """
        symbols_by_name = {
            param_presentation.name: param_presentation.latex_symbol for param_presentation in self.param_presentations
        }
        return LatexTemplate(text).substitute(symbols_by_name)

    @property
    def definitions_in_display_order(self) -> tuple[DefinitionLatex, ...]:
        r"""Return the definitions that the formula's math uses in the order in which a reader sees them, unrendered.

        A reader sees the expression first, then the definitions. A definition applies ``c`` when its right side
        contains ``\c`` itself, such as ``\tmp{u} = \x - \c``. A definition that only uses a name defined with ``\c``,
        such as ``\tmp{v} = \tmp{u}^2``, does not apply ``c``. The definitions come in 3 groups:

        1. the formula's definitions that do not apply ``c``;
        2. the definitions of the shared functions (`shared_function_presentations`);
        3. the formula's definitions that apply ``c``.

        Within a group, the order is breadth-first: the names that the expression uses come first, from left to right,
        then the names that their definitions use, and so on.

        So a definition comes after the first line that uses it, unless only lines of a later group use it. A definition
        that only other texts use, such as a note, comes last in its group.
        """
        own_definitions = self._own_definitions_in_display_order()
        shared_function_definitions = (
            DefinitionLatex(
                shared_function_presentation.definition_left_side,
                shared_function_presentation.definition_right_side,
                shared_function_presentation=shared_function_presentation,
            )
            for shared_function_presentation in self.shared_function_presentations
        )
        return (
            *(DefinitionLatex(left, right) for left, right in own_definitions if not LatexTemplate(right).has_c_marker),
            *shared_function_definitions,
            *(DefinitionLatex(left, right) for left, right in own_definitions if LatexTemplate(right).has_c_marker),
        )

    @property
    def param_descriptions(self) -> tuple[ParamDescription, ...]:
        """Return what a reader sees of each parameter, in the formula's order, with each meaning rendered."""
        descriptions = []
        for param_presentation in self.param_presentations:
            if param_presentation.meaning is None:
                meaning = None
            else:
                meaning = self.render_text_with_symbols(param_presentation.meaning)
            descriptions.append(
                ParamDescription(
                    name=param_presentation.name, latex_symbol=param_presentation.latex_symbol, meaning=meaning
                )
            )
        return tuple(descriptions)

    @property
    def rendered_summary(self) -> str:
        """Return the summary, with each placeholder replaced by its parameter's symbol."""
        return self.render_text_with_symbols(self.summary)

    @property
    def rendered_notes(self) -> tuple[str, ...]:
        """Return the formula's own notes, then the note of each shared function that its math uses.

        In the formula's own notes, each placeholder is replaced by its parameter's symbol. The notes of the shared
        functions follow the order of `shared_function_presentations`.
        """
        own_notes = (self.render_text_with_symbols(note) for note in self.notes)
        shared_function_notes = (
            presentation.note for presentation in self.shared_function_presentations if presentation.note is not None
        )
        return (*own_notes, *shared_function_notes)

    @property
    def rendered_param_conditions(self) -> tuple[str, ...]:
        """Return the parameter conditions, with each placeholder in them replaced by its parameter's symbol."""
        return tuple(self.render_text_with_symbols(condition) for condition in self.param_conditions)

    @property
    def shared_function_presentations(self) -> tuple[SharedFunctionPresentation, ...]:
        """Return the presentations of the shared functions that the formula's math uses, in the order of first use.

        The math is the expression, the formula's own definitions in the order in which a reader sees them, and the
        interval. A shared function whose command appears only in a text for a reader does not count, because such a
        text may say that the formula does not use that function.
        """
        presentations_by_command = {
            command: SharedFunctionPresentationRegistry.presentation_of(command)
            for text in self._math_texts()
            for command, _ in LatexTemplate(text).commands_with_argument_counts
        }
        return tuple(presentation for presentation in presentations_by_command.values() if presentation is not None)

    @classmethod
    def texts_for_a_reader(cls) -> tuple[str, ...]:
        """Return the presentation's unrendered texts for a reader.

        The texts are its parameters' meanings, its summary, its notes and its parameter conditions.
        """
        meanings = [
            param_presentation.meaning
            for param_presentation in cls.param_presentations
            if param_presentation.meaning is not None
        ]
        return (*meanings, cls.summary, *cls.notes, *cls.param_conditions)

    # --------------------------------------------------------------------------
    #  Effect of c
    # --------------------------------------------------------------------------
    def compute_curve_shifts_per_unit_of_c(self, param_values: tuple[float, ...]) -> CurveShiftsPerUnitOfC | None:
        """Return how far a test problem's curve moves per unit of ``c``, or None where `effect_of_c` does not state it.

        Args:
            param_values: The test problem's parameter values, in the order of `Formula.param_names`.
        """
        param_values_by_name = dict(zip(self.formula_cls.param_names, param_values, strict=True))
        return self.effect_of_c.compute_curve_shifts_per_unit_of_c(param_values_by_name)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _build_formula_latex(self, render: Callable[[str], str]) -> FormulaLatex:
        """Return the formula's math with each of its texts rendered by `render`."""
        return FormulaLatex(
            definitions=tuple(
                replace(definition, left_side=render(definition.left_side), right_side=render(definition.right_side))
                for definition in self.definitions_in_display_order
            ),
            expression=render(self.expression),
            interval=render(self.interval),
        )

    @classmethod
    def _math_texts(cls) -> tuple[str, ...]:
        """Return the presentation's LaTeX math in the order in which a reader sees it.

        Their order sets the order of `shared_function_presentations`.
        """
        sides = (side for definition in cls._own_definitions_in_display_order() for side in definition)
        return (cls.expression, *sides, cls.interval)

    @classmethod
    def _own_definitions_in_display_order(cls) -> tuple[tuple[str, str], ...]:
        """Return the pairs of `definitions` in the order of `definitions_in_display_order`."""
        definitions_by_name = {
            LatexTemplate(left_side).temporary_variables_and_functions[0]: (left_side, right_side)
            for left_side, right_side in cls.definitions
        }
        # breadth-first: the loop also visits the names that it appends
        names = list(LatexTemplate(cls.expression).temporary_variables_and_functions)
        for name in names:
            _, right_side = definitions_by_name[name]
            names += [
                used_name
                for used_name in LatexTemplate(right_side).temporary_variables_and_functions
                if used_name not in names
            ]
        # the names not listed yet are used only by texts outside the math, such as notes; `definitions` lists each
        # name before the definitions that use it, so the reverse order lists it after them
        names += [name for name in reversed(definitions_by_name) if name not in names]
        definitions = [definitions_by_name[name] for name in names]
        # the sort is stable, so each group keeps the breadth-first order
        return tuple(sorted(definitions, key=lambda definition: LatexTemplate(definition[1]).has_c_marker))

    @classmethod
    def _validate_required_declarations(cls) -> None:
        """Raise `ValueError` if the subclass leaves out a declaration that `_REQUIRED_DECLARATIONS` names."""
        missing = [name for name in cls._REQUIRED_DECLARATIONS if not hasattr(cls, name)]
        if missing:
            raise ValueError(f"{cls.__name__} does not declare {missing}; a presentation declares each of them.")

    @classmethod
    def _validate_param_presentations(cls) -> None:
        """Raise `ValueError` if `param_presentations` does not hold 1 item per parameter of the formula, in order."""
        presented_names = tuple(param_presentation.name for param_presentation in cls.param_presentations)
        if presented_names != cls.formula_cls.param_names:
            raise ValueError(
                f"{cls.__name__} presents the parameters {list(presented_names)}, but its formula declares "
                f"{list(cls.formula_cls.param_names)}; a presentation presents each parameter, in order."
            )

    @classmethod
    def _validate_definitions(cls) -> None:
        r"""Check the notation of every text, and that each temporary variable and function is defined before its use.

        Raises:
            ValueError: If a text breaks sunnbear's LaTeX notation (`LatexTemplate`); if a left side does not define
                exactly 1 name; if a name is defined twice, used before its definition, or defined and never used.
        """
        defined_names: list[tuple[str, str]] = []
        unused: set[tuple[str, str]] = set()
        for left_side, right_side in cls.definitions:
            left_names = LatexTemplate(left_side).temporary_variables_and_functions
            if len(left_names) != 1:
                raise ValueError(
                    f"{cls.__name__}: the left side {left_side!r} must define exactly 1 name, with 1 "
                    "\\tmp{…} or \\fn{…} marker."
                )
            cls._check_temporary_variables_and_functions_are_defined(
                LatexTemplate(right_side), defined_names, f"the definition of {left_side!r}"
            )
            unused -= set(LatexTemplate(right_side).temporary_variables_and_functions)
            if left_names[0] in defined_names:
                raise ValueError(f"{cls.__name__}: {left_side!r} defines a name that an earlier line defines.")
            defined_names.append(left_names[0])
            unused.add(left_names[0])
        for text in (cls.expression, cls.interval, *cls.texts_for_a_reader()):
            cls._check_temporary_variables_and_functions_are_defined(
                LatexTemplate(text), defined_names, f"the text {text!r}"
            )
            unused -= set(LatexTemplate(text).temporary_variables_and_functions)
        if unused:
            raise ValueError(f"{cls.__name__}: the definitions of {sorted(unused)} are never used.")

    @classmethod
    def _check_temporary_variables_and_functions_are_defined(
        cls, template: LatexTemplate, defined_names: list[tuple[str, str]], where: str
    ) -> None:
        """Raise `ValueError` if `template` uses a temporary variable or function that `defined_names` does not hold."""
        undefined = [name for name in template.temporary_variables_and_functions if name not in defined_names]
        if undefined:
            raise ValueError(f"{cls.__name__}: {where} uses {undefined}, which no earlier definition defines.")

    @classmethod
    def _validate_placeholders(cls) -> None:
        r"""Check that the texts name only parameters of the formula, and that the math names each one.

        A placeholder is ``\param{name}``; the math is the definitions, the expression and the interval.

        Raises:
            ValueError: If a placeholder names an undeclared parameter, or a parameter appears in none of the
                definitions, the expression and the interval.
        """
        param_names = cls.formula_cls.param_names
        math_placeholder_names = {name for text in cls._math_texts() for name in LatexTemplate(text).placeholder_names}
        reader_text_placeholder_names = {
            name for text in cls.texts_for_a_reader() for name in LatexTemplate(text).placeholder_names
        }
        undeclared = sorted((math_placeholder_names | reader_text_placeholder_names) - set(param_names))
        if undeclared:
            raise ValueError(f"{cls.__name__} names the undeclared parameters {undeclared}.")
        absent = [name for name in param_names if name not in math_placeholder_names]
        if absent:
            raise ValueError(
                f"{cls.__name__} leaves the parameters {absent} out of its definitions, expression and interval."
            )

    @classmethod
    def _validate_shared_function_arguments(cls) -> None:
        """Check that each shared function's command has as many arguments as the function, in every text.

        KaTeX reports neither a surplus nor a missing argument: it shows a surplus argument after the function, and
        takes the characters that follow the command for a missing one.

        Raises:
            ValueError: If a command has more or fewer arguments in braces than its function.
        """
        for text in (*cls._math_texts(), *cls.texts_for_a_reader()):
            for command, n_arguments in LatexTemplate(text).commands_with_argument_counts:
                shared_function_presentation = SharedFunctionPresentationRegistry.presentation_of(command)
                if shared_function_presentation is not None:
                    shared_function_presentation.validate_argument_count(
                        n_arguments, text=text, owner_name=cls.__name__
                    )
