"""This package declares the shared functions of `SharedFunctionGroup.PROBABILITY_DISTRIBUTIONS`."""

from .logistic import LOGISTIC_PRESENTATION
from .normal_cdf import NORMAL_CDF_PRESENTATION

# PRESENTATIONS lists the presentations in the order in which a reader sees them within the group.
PRESENTATIONS = (LOGISTIC_PRESENTATION, NORMAL_CDF_PRESENTATION)
