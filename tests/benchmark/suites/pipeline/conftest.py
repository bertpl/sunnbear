"""The fixture of this conftest makes max-div's searches in suite selection start 2 worker processes, not
`SELECTION_N_WORKERS`, in every test of the pipeline, to keep the tests fast."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.selection import suite_selector


@pytest.fixture(autouse=True)
def two_selection_workers(monkeypatch: pytest.MonkeyPatch) -> None:
    """Run max-div's searches with 2 workers; with 1 worker max-div warns that it gains nothing over a single solve."""
    monkeypatch.setattr(suite_selector, "SELECTION_N_WORKERS", 2)
