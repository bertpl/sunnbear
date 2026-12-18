r"""This package declares what a reader sees of each function that several of the catalog's formulas share.

Each module holds 1 `SharedFunctionPresentation`, which gives the function 1 notation in every formula, through its
LaTeX command. Importing this package registers each of them with `SharedFunctionPresentationRegistry`, where
`FormulaPresentation` looks up the commands in a formula's texts.

The declarations follow 2 conventions:

- **the 1st argument of a function is ``\x``** in its `argument_symbols`, `summary` and `note`, as in the formulas' own
  definitions. A temporary variable such as ``\tmp{u}`` would clash with the formulas' own temporary variables;
- **the value for a negative argument comes before the value for a positive argument** in a function that takes 1 value
  per sign of its argument, such as the 2 slopes of `split_slope`. The order holds for the arguments of its LaTeX
  command and for the parameters of its code.
"""

from sunnbear._core.problems.presentation import SharedFunctionPresentationRegistry

from .logistic import LOGISTIC_PRESENTATION
from .normal_cdf import NORMAL_CDF_PRESENTATION
from .signed_power import SIGNED_POWER_PRESENTATION
from .split_power import SPLIT_POWER_PRESENTATION
from .split_slope import SPLIT_SLOPE_PRESENTATION
from .tiny_linear_term import TINY_LINEAR_TERM_PRESENTATION
from .topologists_sine import TOPOLOGISTS_SINE_PRESENTATION
from .uniform_noise import UNIFORM_NOISE_PRESENTATION

for _presentation in (
    LOGISTIC_PRESENTATION,
    NORMAL_CDF_PRESENTATION,
    SIGNED_POWER_PRESENTATION,
    SPLIT_POWER_PRESENTATION,
    SPLIT_SLOPE_PRESENTATION,
    TINY_LINEAR_TERM_PRESENTATION,
    TOPOLOGISTS_SINE_PRESENTATION,
    UNIFORM_NOISE_PRESENTATION,
):
    SharedFunctionPresentationRegistry.register_presentation(_presentation)
