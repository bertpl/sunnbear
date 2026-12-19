"""This package declares what a reader sees of the shared functions of the probability distributions."""

from .logistic import LOGISTIC_PRESENTATION
from .normal_cdf import NORMAL_CDF_PRESENTATION

# The presentations, in the order in which a reader sees them within the group.
PRESENTATIONS = (LOGISTIC_PRESENTATION, NORMAL_CDF_PRESENTATION)
