"""`SharedFunctionPresentation` declares what a reader sees of 1 function that several formulas share."""

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import ClassVar

from .latex_template import LatexTemplate
from .registry import SharedFunctionPresentationRegistry
from .shared_function_group import SharedFunctionGroup


# ==================================================================================================
#  SharedFunctionPresentation
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class SharedFunctionPresentation:
    r"""`SharedFunctionPresentation` declares what a reader sees of 1 function that the code of several formulas calls.

    A formula's LaTeX writes the function as its command, followed by each argument in braces, as in
    ``\splitslope{\tmp{g}}{1}{1 + \param{w}}``. The command stays in the LaTeX that `FormulaPresentation` returns, and a
    consumer defines it as the KaTeX macro `katex_macro`, so that the function looks the same in every formula.

    In `katex_macro` and `definition`, ``#1``, ``#2``, … stand for the function's arguments, as in KaTeX's ``macros``
    option.

    The readers of `summary` and `note` are researchers and math enthusiasts. Engineering-style wording is fine in these
    texts; they need not be mathematically strict.

    Attributes:
        name: The function's name for a reader, such as "Split slope".
        group: The function's group; a reader sees the function listed under that group.
        function: The function that the formulas' code calls. It takes its arguments in the command's order.
        command: The function's LaTeX command, such as ``\splitslope``.
        argument_symbols: The symbol of each argument in LaTeX, such as ``(r"\x", "s_{-}", "s_{+}")``, with which
            `display` shows the function.
        katex_macro: The command's expansion in LaTeX, with ``#1``, ``#2``, … in the places of the function's arguments.
        definition: The function's value in LaTeX math, without the left side of the equation. It may write the
            command of another shared function, which the function then uses (`used_shared_function_presentations`).
        summary: What the function does, as a text for a reader. Its math writes each argument as its symbol.
            The summary leaves out what the name or the definition already shows, such as the shape of a CDF, and says
            what matters for root finding.
        note: Why a formula uses the function, as a text for a reader, or None (default) where the summary says enough.
            `FormulaPresentation.rendered_notes` adds the note to the notes of every formula whose math uses the
            function, so the note must hold for each of those formulas. The note does not repeat the definition.
    """

    name: str
    group: SharedFunctionGroup
    function: Callable[..., float]
    command: str
    argument_symbols: tuple[str, ...]
    katex_macro: str
    definition: str
    summary: str
    note: str | None = None

    # _ARGUMENT matches 1 argument of a KaTeX macro, such as ``#1``; KaTeX allows at most 9.
    _ARGUMENT: ClassVar[re.Pattern[str]] = re.compile(r"#([1-9])")

    def __post_init__(self) -> None:
        r"""Check the command, and the arguments that `katex_macro` and `definition` name.

        Raises:
            ValueError: If any of these holds:

                - `command` is not a backslash followed by letters;
                - `katex_macro` does not name each argument: KaTeX counts the macro's arguments from those that it
                  names;
                - `katex_macro` or `definition` names an argument that the function does not have.
        """
        if re.fullmatch(r"\\[A-Za-z]+", self.command) is None:
            raise ValueError(f"{self.name}: the command {self.command!r} is not a backslash followed by letters.")
        argument_numbers = {str(i + 1) for i in range(len(self.argument_symbols))}
        if set(self._ARGUMENT.findall(self.katex_macro)) != argument_numbers:
            raise ValueError(
                f"{self.name}: the KaTeX macro {self.katex_macro!r} must name each of the function's "
                f"{len(self.argument_symbols)} arguments, and no other."
            )
        if not set(self._ARGUMENT.findall(self.definition)) <= argument_numbers:
            raise ValueError(
                f"{self.name}: the definition {self.definition!r} names an argument beyond the function's "
                f"{len(self.argument_symbols)}."
            )

    @property
    def definition_left_side(self) -> str:
        """Return the left side of the function's definition, in LaTeX: its command with each argument's symbol.

        The left side shows the function's notation once a consumer defines the KaTeX macro.
        """
        return self.command + "".join(f"{{{symbol}}}" for symbol in self.argument_symbols)

    @property
    def definition_right_side(self) -> str:
        """Return the right side of the function's definition, in LaTeX: its value with each argument's symbol."""
        return self._ARGUMENT.sub(lambda match: self.argument_symbols[int(match[1]) - 1], self.definition)

    @property
    def display(self) -> str:
        """Return the equation that defines the function, in LaTeX, with each argument's symbol."""
        return f"{self.definition_left_side} = {self.definition_right_side}"

    @property
    def used_shared_function_presentations(self) -> tuple["SharedFunctionPresentation", ...]:
        """Return the presentations of the other shared functions that the definition uses, directly or through others.

        The order is that of `SharedFunctionPresentationRegistry.presentations_used_by`.
        """
        return SharedFunctionPresentationRegistry.presentations_used_by((self.definition,))

    def validate_used_shared_functions(self) -> None:
        """Check each registered shared function that the presentation's texts write.

        `SharedFunctionPresentationRegistry.register_presentations` calls this once a call's presentations are all
        registered.

        Raises:
            ValueError: If any of these holds:

                - the definition, the summary or the note gives a shared function's command more or fewer arguments in
                  braces than the function has;
                - the definition uses the function itself, directly or through other shared functions.
        """
        for text in (self.definition, self.summary, self.note or ""):
            for command, n_arguments in LatexTemplate(text).commands_with_argument_counts:
                used_presentation = SharedFunctionPresentationRegistry.presentation_of(command)
                if used_presentation is not None:
                    used_presentation.validate_argument_count(n_arguments, text=text, owner_name=self.name)
        if self in self.used_shared_function_presentations:
            raise ValueError(
                f"{self.name}: the definition {self.definition!r} uses the function itself, directly or through other "
                "shared functions."
            )

    @staticmethod
    def symbol_with_argument_latex(symbol: str) -> str:
        """Return the KaTeX macro of a function of 1 argument: `symbol`, then the argument ``#1`` in parentheses."""
        # \left and \right would add a space outside the parentheses, which \mathopen{} and \mathclose{} remove
        return rf"{symbol}\mathopen{{}}\left(#1\right)\mathclose{{}}"

    def validate_argument_count(self, n_arguments: int, *, text: str, owner_name: str) -> None:
        """Check that a text gives the command as many arguments in braces as the function has.

        Args:
            n_arguments: The number of arguments in braces that follow the command in the text.
            text: The text, which the error message quotes.
            owner_name: The name of the class that declares the text, with which the error message starts.

        Raises:
            ValueError: If the command has more or fewer arguments than the function.
        """
        if n_arguments != len(self.argument_symbols):
            raise ValueError(
                f"{owner_name}: {self.command} takes {len(self.argument_symbols)} arguments in braces, but has "
                f"{n_arguments} in {text!r}."
            )
