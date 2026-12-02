"""The fixture of this conftest lets max-div's searches in suite selection start 2 worker processes in every test of
the pipeline, so that a test's searches do not start `SELECTION_N_WORKERS` processes each."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.selection import diverse_selection


@pytest.fixture(autouse=True)
def two_selection_workers(monkeypatch: pytest.MonkeyPatch) -> None:
    """Run max-div's searches with 2 workers; with 1 worker max-div warns that it gains nothing over a single solve."""
    monkeypatch.setattr(diverse_selection, "SELECTION_N_WORKERS", 2)
