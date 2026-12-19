"""This package declares the shared functions of `SharedFunctionGroup.SIGN_DEPENDENT_POWERS_AND_SLOPES`."""

from .signed_power import SIGNED_POWER_PRESENTATION
from .split_power import SPLIT_POWER_PRESENTATION
from .split_slope import SPLIT_SLOPE_PRESENTATION

# PRESENTATIONS lists the presentations in the order in which a reader sees them within the group.
PRESENTATIONS = (SIGNED_POWER_PRESENTATION, SPLIT_POWER_PRESENTATION, SPLIT_SLOPE_PRESENTATION)
