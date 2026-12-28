"""This package holds the shared code of the formulas that shift x, or stretch it.

Most of these formulas stretch x about an end of the domain, and declare `ShiftsOrStretchesX`. The function of such a
formula is defined on a domain with at least 1 end, and ``c`` moves the root without moving an end of that domain toward
the nearer bound of the interval.

The map of ``x`` onto the function's own axis, that is, onto the argument ``u`` at which the function is evaluated,
depends on the domain:

- for a domain that runs from 0 up to an upper end, which can be infinite, `shifted_or_stretched_position_and_offsets`
  computes the map;
- for a domain whose only end is the point 1, `distance_from_one_and_offset_from_root` computes the map;
- for another domain, the formula passes a shifted x to one of these functions, or maps x itself.

The package holds:

- the map of ``x`` onto the function's own axis;
- the LaTeX of that map;
- the presentation notes on how ``c`` moves the function, and on how the map is computed;
- in `shift_or_stretch_about_upper_bound`, the map, its LaTeX and its notes for the formulas that stretch x about the
  upper bound of the interval.
"""

from .distance_from_one_and_offset_from_root import distance_from_one_and_offset_from_root
from .position_latex import (
    HALF_LINE_POSITION_LATEX,
    position_in_two_ended_domain_latex,
    position_on_half_line_latex,
)
from .shift_or_stretch_about_upper_bound import (
    POSITION_SHIFTED_OR_STRETCHED_ABOUT_UPPER_BOUND_LATEX,
    SHIFT_OR_STRETCH_ABOUT_UPPER_BOUND_EFFECT_OF_C,
    position_and_offset_shifted_or_stretched_about_upper_bound,
    stretch_about_upper_bound_note,
)
from .shifted_or_stretched_position_and_offsets import shifted_or_stretched_position_and_offsets
from .shifts_or_stretches_x_notes import (
    shifted_or_stretched_offset_from_root_note,
    shifted_or_stretched_position_and_offsets_note,
    shifts_or_stretches_x_note,
)

__all__ = [
    "HALF_LINE_POSITION_LATEX",
    "POSITION_SHIFTED_OR_STRETCHED_ABOUT_UPPER_BOUND_LATEX",
    "SHIFT_OR_STRETCH_ABOUT_UPPER_BOUND_EFFECT_OF_C",
    "distance_from_one_and_offset_from_root",
    "position_and_offset_shifted_or_stretched_about_upper_bound",
    "position_in_two_ended_domain_latex",
    "position_on_half_line_latex",
    "shifted_or_stretched_offset_from_root_note",
    "shifted_or_stretched_position_and_offsets",
    "shifted_or_stretched_position_and_offsets_note",
    "shifts_or_stretches_x_note",
    "stretch_about_upper_bound_note",
]
