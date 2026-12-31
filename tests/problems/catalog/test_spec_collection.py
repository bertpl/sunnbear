"""Every module with data for the shared tests of the formulas is collected, so none is left out because of its name."""

import importlib
from pathlib import Path

import tests.problems.catalog as catalog_tests
from tests.problems.catalog.spec_collection import collect_mpmath_comparison_specs


def test_no_module_with_data_is_left_out():
    """Every entry of every file that defines the constant ``MPMATH_COMPARISON_SPECS`` is collected.

    A file with a misspelled name, or in a folder without an ``__init__.py``, would otherwise be left out without a
    message.
    """
    # --- arrange ----------------------
    folder = Path(catalog_tests.__file__).parent
    files = [path for path in folder.rglob("*.py") if "\nMPMATH_COMPARISON_SPECS" in path.read_text(encoding="utf-8")]

    # --- act --------------------------
    collected_specs = list(collect_mpmath_comparison_specs())

    # --- assert -----------------------
    assert files
    for path in files:
        module_name = ".".join([catalog_tests.__name__, *path.relative_to(folder).with_suffix("").parts])
        for spec in importlib.import_module(module_name).MPMATH_COMPARISON_SPECS:
            assert any(spec is collected_spec for collected_spec in collected_specs), path
