"""This module searches the folders of the catalog's tests for the data that compares the formulas with mpmath."""

import importlib
import pkgutil
from collections.abc import Iterator

import tests.problems.catalog as catalog_tests
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec


def collect_mpmath_comparison_specs() -> Iterator[MpmathComparisonSpec]:
    """Yield the entries of every module ``mpmath_comparison_specs`` below the catalog's tests: 1 spec for each formula
    that `test_formula_agrees_with_mpmath` compares with mpmath.

    A module in a folder without an ``__init__.py`` is skipped without a message.
    """
    for module_info in pkgutil.walk_packages(catalog_tests.__path__, prefix=f"{catalog_tests.__name__}."):
        if module_info.name.endswith(".mpmath_comparison_specs"):
            yield from importlib.import_module(module_info.name).MPMATH_COMPARISON_SPECS
