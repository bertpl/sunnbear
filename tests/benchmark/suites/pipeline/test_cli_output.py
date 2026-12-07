"""`use_line_buffered_stdout` makes a stdout that is a text file line-buffered, and leaves any other stdout as it is."""

import io
import sys

from sunnbear._core.benchmark.suites.pipeline.cli_output import use_line_buffered_stdout


def test_a_text_file_stdout_becomes_line_buffered(monkeypatch):
    """A stdout opened as a text file, as a redirect to a log file opens it, writes each line as it is printed."""
    # --- arrange ----------------------
    stdout = io.TextIOWrapper(io.BytesIO())
    monkeypatch.setattr(sys, "stdout", stdout)

    # --- act --------------------------
    use_line_buffered_stdout()

    # --- assert -----------------------
    assert stdout.line_buffering


def test_a_stdout_of_another_kind_is_left_as_it_is(monkeypatch):
    """A stdout that is no text file, such as a `StringIO`, has no buffering to change, and the call does nothing."""
    # --- arrange ----------------------
    stdout = io.StringIO()
    monkeypatch.setattr(sys, "stdout", stdout)

    # --- act --------------------------
    use_line_buffered_stdout()

    # --- assert -----------------------
    assert sys.stdout is stdout
