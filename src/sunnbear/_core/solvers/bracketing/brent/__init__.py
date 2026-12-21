"""This package holds `Brent`, its variants and its built-in configs; importing it registers the configs."""

from . import configs, presentation
from .solver import Brent
from .variant import BrentVariant
