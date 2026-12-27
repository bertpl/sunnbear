"""The coefficients of the Riemann-Siegel formula in the package are those that
`scripts/generate_riemann_siegel_coefficients.py` computes, and they do not depend on the script's number of digits."""

import re
from pathlib import Path
from types import ModuleType

from sunnbear._core.utils.math_functions.special_functions.hardy_z import riemann_siegel_coefficients


def test_every_coefficient_is_the_same_with_more_digits(riemann_siegel_script: ModuleType):
    """Every coefficient of the package's table equals the one that the script computes with 50 more digits."""
    # --- arrange ----------------------
    table = riemann_siegel_coefficients.RIEMANN_SIEGEL_COEFFICIENTS

    # --- act --------------------------
    rows = riemann_siegel_script.compute_correction_coefficients(riemann_siegel_script.N_DIGITS + 50)

    # --- assert -----------------------
    assert [row.tolist() for row in table] == rows


def test_the_script_writes_the_table_of_the_package(riemann_siegel_script: ModuleType, tmp_path, monkeypatch):
    """Run on a copy of the module with an empty table, the script writes the package's module, byte for byte."""
    # --- arrange ----------------------
    shipped_source = Path(riemann_siegel_coefficients.__file__).read_text()
    module_path = tmp_path / "riemann_siegel_coefficients.py"
    module_path.write_text(
        re.sub("# fmt: off\n.*# fmt: on\n", "# fmt: off\n# fmt: on\n", shipped_source, flags=re.DOTALL)
    )
    monkeypatch.setattr(riemann_siegel_script, "_COEFFICIENTS_MODULE_PATH", module_path)

    # --- act --------------------------
    riemann_siegel_script.main()

    # --- assert -----------------------
    assert module_path.read_text() == shipped_source
