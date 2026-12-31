"""This module collects the data that each folder of the catalog's tests holds for the shared tests of the formulas."""

import importlib
import pkgutil
from collections.abc import Iterator

import tests.problems.catalog as catalog_tests
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec


def collect_mpmath_comparison_specs() -> Iterator[MpmathComparisonSpec]:
    """Yield the entries of every module ``mpmath_comparison_specs`` below the catalog's tests."""
    for module_info in pkgutil.walk_packages(catalog_tests.__path__, prefix=f"{catalog_tests.__name__}."):
        if module_info.name.endswith(".mpmath_comparison_specs"):
            yield from importlib.import_module(module_info.name).MPMATH_COMPARISON_SPECS
