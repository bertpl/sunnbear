"""This package holds the difference of 2 values of each incomplete and complete elliptic integral.

- `first_and_second_kind`: the integrals of the 1st and 2nd kind;
- `third_kind`: the integrals of the 3rd kind.
"""

from .first_and_second_kind import (
    complete_elliptic_integral_first_kind_difference,
    complete_elliptic_integral_second_kind_difference,
    incomplete_elliptic_integral_first_kind_difference,
    incomplete_elliptic_integral_second_kind_difference,
)
from .third_kind import (
    complete_elliptic_integral_third_kind_difference,
    incomplete_elliptic_integral_third_kind_difference,
)

__all__ = [
    "complete_elliptic_integral_first_kind_difference",
    "complete_elliptic_integral_second_kind_difference",
    "complete_elliptic_integral_third_kind_difference",
    "incomplete_elliptic_integral_first_kind_difference",
    "incomplete_elliptic_integral_second_kind_difference",
    "incomplete_elliptic_integral_third_kind_difference",
]
