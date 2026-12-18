"""This package holds `EffectOfC`, the base class of the ways in which a formula applies its parameter ``c``.

Each formula's presentation declares 1 instance of a subclass in `FormulaPresentation.effect_of_c`:

- `ShiftsXOrY` shifts the function along the x-axis, the y-axis or both, and declares the amount of each shift per unit
  of ``c``;
- `ScalesX` scales the function along the x-axis;
- `ShiftsOrStretchesX` shifts the function along the x-axis, or stretches it about an end of its domain;
- `ShiftsSinePhase` shifts the phase of a sine within the function;
- `OtherEffectOfC` is a way that fits none of these, described by its own sentence.

Every subclass gives a sentence that describes its way of applying ``c`` to a reader; a `ShiftsXOrY` also gives a test
problem's shifts of its curve per unit of ``c``, as a `CurveShiftsPerUnitOfC`.
"""

from .base import EffectOfC
from .curve_shifts_per_unit_of_c import CurveShiftsPerUnitOfC
from .other_effect_of_c import OtherEffectOfC
from .scales_x import ScalesX
from .shifts_or_stretches_x import ShiftsOrStretchesX
from .shifts_sine_phase import ShiftsSinePhase
from .shifts_x_or_y import ShiftsXOrY
