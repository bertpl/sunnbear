"""`CRange` is the range within which the benchmark samples a test problem's parameter ``c``."""

from dataclasses import dataclass


# ==================================================================================================
#  CRange
# ==================================================================================================
@dataclass(frozen=True)
class CRange:
    """A `CRange` is a range ``[c_min, c_max]`` of the parameter ``c``; a calibrated c-range holds ``c = 0`` inside it.

    Attributes:
        c_min: Lower end of the c-range.
        c_max: Upper end of the c-range.
    """

    c_min: float
    c_max: float

    def __post_init__(self) -> None:
        """Reject a c-range that is not genuine: it must satisfy ``c_min < c_max``."""
        if not self.c_min < self.c_max:
            raise ValueError(f"A c-range must satisfy c_min < c_max (got {self.c_min}..{self.c_max}).")
