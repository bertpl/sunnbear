"""`GoldenRatioWalk` visits each item of a sequence once, and can keep the visited items evenly spread at any point."""

import itertools
import math
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Self

_INVERSE_GOLDEN_RATIO = (math.sqrt(5.0) - 1.0) / 2.0


# ==================================================================================================
#  GoldenRatioWalk
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class GoldenRatioWalk:
    """`GoldenRatioWalk` visits each of the indices 0 to `n_items - 1` once, with a fixed step.

    The walk starts at index 0 and always moves ahead by the same step, modulo `n_items`. It visits every index once,
    because the step is coprime to `n_items`.

    If `new_walks` chose the step, the visited indices are spread evenly over all indices at any point of the walk, so a
    caller can stop after any number of them.

    Attributes:
        n_items: The number of indices, at least 1.
        step: The distance from each visited index to the next one, which is coprime to `n_items`.
    """

    n_items: int
    step: int

    def __post_init__(self) -> None:
        """Check that the walk visits every index.

        Raises:
            ValueError: If `n_items` is below 1, or if `step` is not coprime to `n_items`.
        """
        if self.n_items < 1:
            raise ValueError(f"A GoldenRatioWalk needs at least 1 item (got n_items={self.n_items}).")
        if math.gcd(self.step, self.n_items) != 1:
            raise ValueError(
                f"The step of a GoldenRatioWalk must be coprime to n_items (got step={self.step}, "
                f"n_items={self.n_items})."
            )

    def __iter__(self) -> Iterator[int]:
        """Yield each index from 0 to `n_items - 1` once, starting at 0."""
        index = 0
        for _ in range(self.n_items):
            yield index
            index = (index + self.step) % self.n_items

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _find_nearest_valid_step(target: int, *, n_items: int) -> int:
        """Return the integer nearest to `target` that is coprime to `n_items`; the larger one on a tie.

        The step lies between 1 and ``n_items - 1``, except that the only step for 1 item is 1.
        """
        return next(
            step
            for distance in itertools.count()
            for step in (target + distance, target - distance)
            if 1 <= step < max(n_items, 2) and math.gcd(step, n_items) == 1
        )

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def new_walks(cls, *, n_items: int, n_walks: int) -> tuple[Self, ...]:
        """Return walks whose steps are multiples of the golden ratio, modulo `n_items`, for the caller to compare.

        The step of walk `j`, counted from 1, is `n_items` times the fractional part of ``j * (sqrt(5) - 1)/2``, rounded
        to the nearest integer that is coprime to `n_items`. For few items, several walks can have the same
        step.

        Each walk spreads its indices evenly, because no fraction with a small denominator is close to the golden ratio,
        so the walk needs many steps to come back near an index that it visited.

        But where an index stands for a combination of several values, as in a grid, the first combinations of a walk
        can still form stripes: parallel lines with gaps between them. Another of these walks can avoid the stripes.
        """
        walks = []
        for j in range(1, n_walks + 1):
            target = round(n_items * (j * _INVERSE_GOLDEN_RATIO % 1.0))
            walks.append(cls(n_items=n_items, step=cls._find_nearest_valid_step(target, n_items=n_items)))
        return tuple(walks)
