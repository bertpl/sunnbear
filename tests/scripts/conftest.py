"""The fixtures give the tests the modules of the scripts in `scripts/`, which are not part of the package."""

import importlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

_PACKAGE_DIR = Path(__file__).resolve().parents[2] / "scripts" / "literature_test_problems"
_RELEASE_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "release.py"
_BUILD_DETAILS_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "generate_benchmark_suites_build_details.py"


@pytest.fixture(scope="session")
def script_modules() -> dict[str, ModuleType]:
    """Return the script's modules that the tests use, keyed by name.

    They are imported by path, because the `scripts` folder is not an installed package.
    """
    spec = importlib.util.spec_from_file_location(
        "literature_test_problems", _PACKAGE_DIR / "__init__.py", submodule_search_locations=[str(_PACKAGE_DIR)]
    )
    package = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = package
    spec.loader.exec_module(package)
    return {
        name: importlib.import_module(f"literature_test_problems.{name}")
        for name in (
            "data_files",
            "statuses",
            "overview",
            "formulas",
        )
    }


@pytest.fixture(scope="session")
def release() -> ModuleType:
    """Return `scripts/release.py`, imported by path: the script is not part of the package."""
    return _import_script("release_script", _RELEASE_SCRIPT)


@pytest.fixture(scope="session")
def build_details_script() -> ModuleType:
    """Return `scripts/generate_benchmark_suites_build_details.py`, imported by path: the script is not part of the
    package."""
    return _import_script("build_details_script", _BUILD_DETAILS_SCRIPT)


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _import_script(module_name: str, script_path: Path) -> ModuleType:
    """Import the script at `script_path` as the module `module_name`, registered in `sys.modules`, where
    `dataclasses` looks the module up while one of the script's dataclasses is defined."""
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module
