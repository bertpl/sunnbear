"""This module searches the folders of the catalog's tests for the data of the tests that each cover many formulas.

A module with such data in a folder without an ``__init__.py`` is skipped without a message.
"""

import importlib
import pkgutil
from collections.abc import Iterator
from types import ModuleType

import tests.problems.catalog as catalog_tests
from tests.problems.helpers.finite_values import FiniteValuesSpec
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.problems.helpers.sign_change import SignChangeSpec


def collect_mpmath_comparison_specs() -> Iterator[MpmathComparisonSpec]:
    """Yield the entries of every module ``mpmath_comparison_specs`` below the catalog's tests: 1 spec for each formula
    that `test_formula_agrees_with_mpmath` compares with mpmath."""
    for module in _import_modules_named("mpmath_comparison_specs"):
        yield from module.MPMATH_COMPARISON_SPECS


def collect_sign_change_specs() -> Iterator[SignChangeSpec]:
    """Yield the entries of every module ``sign_change_specs`` below the catalog's tests: 1 spec for each formula that
    `test_formula_changes_sign_next_to_its_roots` checks."""
    for module in _import_modules_named("sign_change_specs"):
        yield from module.SIGN_CHANGE_SPECS


def collect_finite_values_specs() -> Iterator[FiniteValuesSpec]:
    """Yield the entries of every module ``finite_values_specs`` below the catalog's tests: 1 spec for each formula that
    `test_formula_is_finite_where_it_could_fail` checks."""
    for module in _import_modules_named("finite_values_specs"):
        yield from module.FINITE_VALUES_SPECS


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _import_modules_named(name: str) -> Iterator[ModuleType]:
    """Import and yield every module with this name below the catalog's tests."""
    for module_info in pkgutil.walk_packages(catalog_tests.__path__, prefix=f"{catalog_tests.__name__}."):
        if module_info.name.endswith(f".{name}"):
            yield importlib.import_module(module_info.name)
