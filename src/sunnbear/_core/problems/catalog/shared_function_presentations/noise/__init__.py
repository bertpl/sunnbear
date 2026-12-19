"""This package declares the shared functions of `SharedFunctionGroup.NOISE`."""

from .centered_uniform_noise import CENTERED_UNIFORM_NOISE_PRESENTATION
from .uniform_noise import UNIFORM_NOISE_PRESENTATION

# PRESENTATIONS lists the presentations in the order in which a reader sees them within the group.
PRESENTATIONS = (UNIFORM_NOISE_PRESENTATION, CENTERED_UNIFORM_NOISE_PRESENTATION)
