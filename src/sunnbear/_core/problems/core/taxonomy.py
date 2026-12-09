"""The formula taxonomy is a tree whose inner nodes are categories and whose leaves are formulas.

Every node has a number: a tuple of positive integers, e.g. ``(2, 1, 1)``, rendered ``2.1.1``.
Dropping the last element of a node's number gives its parent's number, so ``(2, 1)`` is the
parent of ``(2, 1, 1)``.

The number of a formula therefore names the formula's categories from the top level down, and
sorting by number sorts in category order.

`FormulaTaxonomyNode` is the base class of `Formula` and `FormulaCategory` and holds what the 2 kinds
of node share.

`FormulaRegistry` checks how the nodes relate to one another; its module docstring says when.
"""

import re
from typing import ClassVar

from sunnbear._core.utils.slugify import slugify


# ==================================================================================================
#  FormulaTaxonomyNode
# ==================================================================================================
class FormulaTaxonomyNode:
    """`FormulaTaxonomyNode` is the base class of a node of the formula taxonomy: a category or a formula.

    Class attributes:
        number: The node's place in the taxonomy, a non-empty tuple of positive integers.
        name: Display name, e.g. "Odd power".
    """

    number: ClassVar[tuple[int, ...]]
    name: ClassVar[str]

    # --------------------------------------------------------------------------
    #  Taxonomy numbers
    # --------------------------------------------------------------------------
    @staticmethod
    def format_number(number: tuple[int, ...]) -> str:
        """Render a taxonomy number with dots, e.g. ``(2, 1, 1)`` as ``2.1.1``."""
        return ".".join(str(n) for n in number)

    @staticmethod
    def parse_number(text: str) -> tuple[int, ...]:
        """Parse a rendered taxonomy number, e.g. ``2.1.1``, back into a tuple.

        Raises:
            ValueError: If `text` is not a dot-separated list of positive integers.
        """
        if not re.fullmatch(r"[1-9][0-9]*(\.[1-9][0-9]*)*", text):
            raise ValueError(f"Invalid taxonomy number: {text!r}")
        return tuple(int(part) for part in text.split("."))

    @staticmethod
    def compute_formula_similarity(formula_number: tuple[int, ...], other_formula_number: tuple[int, ...]) -> float:
        """Return how closely 2 formulas are related in the taxonomy, from 0 to 1.

        The similarity is the number of leading elements that the 2 numbers share, divided by the length of the longer
        number: ``(1, 2, 3)`` and ``(1, 2, 4, 5)`` share 2 elements, and the longer number has 4, so their similarity
        is 0.5.

        It is symmetric, 1 only for 2 equal numbers, and 0 for formulas of different top-level categories.

        Dividing by the longer length gives 2 equal formula numbers a similarity of 1 at every depth of the taxonomy,
        whereas a plain count of shared elements would grow with the depth.
        """
        n_shared_elements = 0
        for element, other_element in zip(formula_number, other_formula_number, strict=False):
            if element != other_element:
                break
            n_shared_elements += 1
        return n_shared_elements / max(len(formula_number), len(other_formula_number))

    @staticmethod
    def compute_family_number(formula_number: tuple[int, ...]) -> tuple[int, ...]:
        """Return the number of a formula's family: the first 2 elements of its number, e.g. ``(2, 11)``."""
        return formula_number[:2]

    # --------------------------------------------------------------------------
    #  Node properties and validation
    # --------------------------------------------------------------------------
    @property
    def name_slug(self) -> str:
        """Return `name` as a lowercase identifier, e.g. ``linear_plus_odd_power``; catalog file names carry it."""
        return slugify(self.name)

    @property
    def label(self) -> str:
        """Return the class name and dotted number, e.g. ``LinearPlusEvenPower (2.1.1)``, for error messages."""
        return f"{type(self).__name__} ({self.format_number(self.number)})"

    @classmethod
    def _validate_number_and_name(cls, min_number_length: int) -> None:
        """Check that `number` and `name` are declared; `number` needs `min_number_length` or more positive integers.

        Raises:
            TypeError: If `number` or `name` is missing, or `number` is not a tuple of integers.
            ValueError: If `number` is shorter than `min_number_length`, or has an element below 1.
        """
        for attr in ("number", "name"):
            if not hasattr(cls, attr):
                raise TypeError(f"{cls.__name__} must define {attr}.")
        number = cls.number
        # bool is an int subclass, but True as a number element is certainly a mistake
        if not isinstance(number, tuple) or any(isinstance(n, bool) or not isinstance(n, int) for n in number):
            raise TypeError(f"{cls.__name__}.number must be a tuple of integers (got {number!r}).")
        if len(number) < min_number_length:
            raise ValueError(
                f"{cls.__name__}.number must have at least {min_number_length} element(s) (got {number!r})."
            )
        if any(n < 1 for n in number):
            raise ValueError(f"{cls.__name__}.number must contain only positive integers (got {number!r}).")
