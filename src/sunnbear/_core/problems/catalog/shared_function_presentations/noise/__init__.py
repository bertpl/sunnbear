"""This package declares the shared functions of `SharedFunctionGroup.NOISE`."""

from .centered_uniform_noise import CENTERED_UNIFORM_NOISE_PRESENTATION
from .log_scale_smooth_noise import LOG_SCALE_SMOOTH_NOISE_PRESENTATION
from .smooth_uniform_noise import SMOOTH_UNIFORM_NOISE_PRESENTATION
from .uniform_noise import UNIFORM_NOISE_PRESENTATION

# PRESENTATIONS lists the presentations in the order in which a reader sees them within the group.
PRESENTATIONS = (
    UNIFORM_NOISE_PRESENTATION,
    CENTERED_UNIFORM_NOISE_PRESENTATION,
    SMOOTH_UNIFORM_NOISE_PRESENTATION,
    LOG_SCALE_SMOOTH_NOISE_PRESENTATION,
)
