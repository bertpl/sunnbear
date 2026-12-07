"""This module configures how the process writes to stdout."""

import io
import sys


def use_line_buffered_stdout() -> None:
    """Make stdout write each line as it is printed, also when it is redirected to a file.

    A redirected stdout is block-buffered by default, so a log file of a long run would show its lines only once a
    block fills up. A stdout that is not a `io.TextIOWrapper` is left as it is.
    """
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(line_buffering=True)
