"""This package holds the shipped formulas and their categories, one directory per category.

The catalog tests check this layout convention:

- a category is a package ``c<NN>_<slug>/`` whose ``__init__.py`` defines one `FormulaCategory`
  subclass and imports the package's modules and subpackages
- a formula is a module ``f<NN>_<slug>.py`` defining one `Formula` subclass
- ``<NN>`` is the last element of the category's or formula's number, zero-padded to 2 digits, and ``<slug>`` is its
  ``name_slug``; the directory path therefore reads as the full number, e.g.
  ``c02_standard_function_families/c01_polynomials/c01_simple_polynomials/f01_linear_plus_even_power.py`` is formula
  ``2.1.1.1``

The package `presentation_notes` holds the presentation notes that formulas of several categories share, and the package
`shared_function_presentations` declares what a reader sees of each function that several formulas share.

`FORMULA_DESIGN.md` in this folder gives the guidelines for designing a formula and its recipes, and
`PARAMETER_NAMES.md` is the guide to the names of the formulas' parameters.

The file `precomputed_param_tuples.json` holds the tuples of every shipped recipe that uses only a subset of its
combinations (`ParamRecipe.n_tuples`). `make precomputed-data` updates the file after a change to a recipe.

Importing this package registers every shipped formula and category, and the file with the precomputed tuples.
"""

from pathlib import Path

from sunnbear._core.problems.core.param_tuple_building import PrecomputedParamTuplesRegistry

# The formulas' presentations look up the shared functions, so this import precedes those of the categories.
from . import shared_function_presentations  # isort: split

from . import (
    c01_published_test_problems,
    c02_standard_function_families,
    c03_purpose_built_functions,
    c99_user_defined_functions,
)

PRECOMPUTED_PARAM_TUPLES_PATH = Path(__file__).with_name("precomputed_param_tuples.json")
PrecomputedParamTuplesRegistry.register_file(PRECOMPUTED_PARAM_TUPLES_PATH)
