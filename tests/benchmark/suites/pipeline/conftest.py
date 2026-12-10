"""The fixture of this conftest makes max-div's searches in suite selection start 2 worker processes, not each
selector's `n_search_workers`, in every test of the pipeline, to keep the tests fast."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.selection import SuiteSelector


@pytest.fixture(autouse=True)
def two_search_workers(monkeypatch: pytest.MonkeyPatch) -> None:
    """Run max-div's searches with 2 workers; with 1 worker max-div warns that it gains nothing over a single solve.

    The fixture sets `n_search_workers` to 2 on every selector class that defines its own value; a class that inherits
    the value gets 2 from its base class, so no selector class keeps more than 2 workers.
    """
    unvisited_selector_classes = [SuiteSelector]
    while unvisited_selector_classes:
        selector_cls = unvisited_selector_classes.pop()
        unvisited_selector_classes += selector_cls.__subclasses__()
        if "n_search_workers" in vars(selector_cls):
            monkeypatch.setattr(selector_cls, "n_search_workers", 2)
