"""This package holds the shared code of the formulas that shift x, or stretch it.

Most of these formulas stretch x about an end of the domain, and declare `ShiftsOrStretchesX`. Each one's function is
defined on a domain with at least 1 end, and ``c`` moves the root without moving an end of that domain toward the nearer
bound of the interval.

`shifted_or_stretched_position_and_offsets` maps ``x`` onto the function's own axis, for a domain that runs from 0 up
to an upper end, which can be infinite. A formula with another domain passes a shifted x to that function, or maps x
itself.

The package holds:

- the map of ``x`` onto the function's own axis, that is, onto the argument ``u`` at which the function is evaluated;
- the LaTeX of that map;
- the presentation notes on how ``c`` moves the function, and on how the map is computed;
- in `stretch_about_upper_bound`, the same for the formulas that stretch x about the upper bound of the interval,
  because their function overflows not far right of it.
"""

from .position_latex import (
    HALF_LINE_POSITION_LATEX,
    position_in_two_ended_domain_latex,
    position_on_half_line_latex,
)
from .shifted_or_stretched_position_and_offsets import shifted_or_stretched_position_and_offsets
from .shifts_or_stretches_x_notes import (
    shifted_or_stretched_offset_from_root_note,
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
)
from .stretch_about_upper_bound import (
    POSITION_STRETCHED_ABOUT_UPPER_BOUND_LATEX,
    STRETCH_ABOUT_UPPER_BOUND_EFFECT_OF_C,
    position_and_offset_stretched_about_upper_bound,
    stretch_about_upper_bound_note,
)

__all__ = [
    "HALF_LINE_POSITION_LATEX",
    "POSITION_STRETCHED_ABOUT_UPPER_BOUND_LATEX",
    "STRETCH_ABOUT_UPPER_BOUND_EFFECT_OF_C",
    "position_and_offset_stretched_about_upper_bound",
    "position_in_two_ended_domain_latex",
    "position_on_half_line_latex",
    "shifted_or_stretched_offset_from_root_note",
    "shifted_or_stretched_position_and_offsets",
    "shifted_or_stretched_position_and_offsets_note",
    "shifts_or_stretches_x_note",
    "stretch_about_upper_bound_note",
]
