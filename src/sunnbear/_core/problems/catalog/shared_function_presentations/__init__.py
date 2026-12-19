r"""This package declares what a reader sees of each function that several of the catalog's formulas share.

Each module holds 1 `SharedFunctionPresentation`, which gives the function 1 notation in every formula, through its
LaTeX command. Importing this package registers each presentation with `SharedFunctionPresentationRegistry`, where
`FormulaPresentation` looks up the commands in a formula's texts.

The modules sit in 1 subpackage per `SharedFunctionGroup`, named after the group's member of `SharedFunctionGroup` in
lowercase, such as ``float64_helpers`` for `SharedFunctionGroup.FLOAT64_HELPERS`, and each subpackage lists its
presentations in the order in which a reader sees them within the group.

The declarations follow 2 conventions:

- **the 1st argument of a function is ``\x``** in its `argument_symbols`, `summary` and `note`, as in the formulas' own
  definitions. A temporary variable such as ``\tmp{u}`` would clash with the formulas' own temporary variables;
- **the value for a negative argument comes before the value for a positive argument** in a function that takes 1 value
  per sign of its argument, such as the 2 slopes of `split_slope`. The order holds for the arguments of its LaTeX
  command and for the parameters of its code.
"""

from sunnbear._core.problems.presentation import SharedFunctionPresentationRegistry

from . import float64_helpers, noise, oscillation, probability_distributions, sign_dependent_powers_and_slopes

# One call registers all presentations, so that the registry checks each presentation's use of other shared
# functions after all of them are registered.
SharedFunctionPresentationRegistry.register_presentations(
    *sign_dependent_powers_and_slopes.PRESENTATIONS,
    *float64_helpers.PRESENTATIONS,
    *noise.PRESENTATIONS,
    *oscillation.PRESENTATIONS,
    *probability_distributions.PRESENTATIONS,
)
