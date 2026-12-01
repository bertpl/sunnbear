"""`CRange` is the benchmark's sampling range for a test problem's parameter ``c``."""

from dataclasses import dataclass


# ==================================================================================================
#  CRange
# ==================================================================================================
@dataclass(frozen=True)
class CRange:
    """A `CRange` is a range ``[c_min, c_max]`` of the parameter ``c``.

    Construction raises `ValueError` unless ``c_min < c_max``.
    """

    c_min: float
    c_max: float

    def __post_init__(self) -> None:
        """Reject a c-range whose ends are reversed or equal: a c-range must satisfy ``c_min < c_max``."""
        if not self.c_min < self.c_max:
            raise ValueError(f"A c-range must satisfy c_min < c_max (got {self.c_min}..{self.c_max}).")
