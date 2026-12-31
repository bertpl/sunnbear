"""The fixtures give the tests the modules of the scripts in `scripts/`, which are not part of the package."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

_RELEASE_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "release.py"
_BUILD_DETAILS_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "generate_benchmark_suites_build_details.py"
_FIXED_TEST_PROBLEMS_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "generate_fixed_test_problems.py"
_RIEMANN_SIEGEL_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "generate_riemann_siegel_coefficients.py"


@pytest.fixture(scope="session")
def release() -> ModuleType:
    """Return `scripts/release.py`, imported by path: the script is not part of the package."""
    return _import_script("release_script", _RELEASE_SCRIPT)


@pytest.fixture(scope="session")
def build_details_script() -> ModuleType:
    """Return `scripts/generate_benchmark_suites_build_details.py`, imported by path: the script is not part of the
    package."""
    return _import_script("build_details_script", _BUILD_DETAILS_SCRIPT)


@pytest.fixture(scope="session")
def fixed_test_problems_script() -> ModuleType:
    """Return `scripts/generate_fixed_test_problems.py`, imported by path: the script is not part of the package."""
    return _import_script("fixed_test_problems_script", _FIXED_TEST_PROBLEMS_SCRIPT)


@pytest.fixture(scope="session")
def riemann_siegel_script() -> ModuleType:
    """Return `scripts/generate_riemann_siegel_coefficients.py`, imported by path: the script is not part of the
    package."""
    return _import_script("riemann_siegel_script", _RIEMANN_SIEGEL_SCRIPT)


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
