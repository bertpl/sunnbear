"""This package declares what a reader sees of the shared functions of the sign-dependent powers and slopes."""

from .signed_power import SIGNED_POWER_PRESENTATION
from .split_power import SPLIT_POWER_PRESENTATION
from .split_slope import SPLIT_SLOPE_PRESENTATION

# The presentations, in the order in which a reader sees them within the group.
PRESENTATIONS = (SIGNED_POWER_PRESENTATION, SPLIT_POWER_PRESENTATION, SPLIT_SLOPE_PRESENTATION)
