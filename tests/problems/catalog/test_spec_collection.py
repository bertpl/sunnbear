"""Every module with data for the tests that each cover many formulas is collected."""

import importlib
from pathlib import Path

import pytest

import tests.problems.catalog as catalog_tests

from .spec_collection import collect_finite_values_specs, collect_mpmath_comparison_specs, collect_sign_change_specs


@pytest.mark.parametrize(
    "constant_name, collect_specs",
    [
        ("MPMATH_COMPARISON_SPECS", collect_mpmath_comparison_specs),
        ("SIGN_CHANGE_SPECS", collect_sign_change_specs),
        ("FINITE_VALUES_SPECS", collect_finite_values_specs),
    ],
)
def test_no_module_with_data_is_left_out(constant_name, collect_specs):
    """Every entry of every file that defines the constant is collected.

    A file with a misspelled name, or in a folder without an ``__init__.py``, would otherwise be left out without a
    message.
    """
    # --- arrange ----------------------
    folder = Path(catalog_tests.__file__).parent
    files = [path for path in folder.rglob("*.py") if f"\n{constant_name}" in path.read_text(encoding="utf-8")]

    # --- act --------------------------
    collected_specs = list(collect_specs())

    # --- assert -----------------------
    assert files
    for path in files:
        module_name = ".".join([catalog_tests.__name__, *path.relative_to(folder).with_suffix("").parts])
        for spec in getattr(importlib.import_module(module_name), constant_name):
            assert any(spec is collected_spec for collected_spec in collected_specs), path
