"""This package holds the public API for readers who want to see how the benchmark suites are built and what they hold.

A user who benchmarks a solver needs none of it. Like the main API's modules, its modules only re-export names that
`sunnbear._core` implements. Its module `pipeline` holds the build details of the shipped benchmark suites, the
function that loads them, and the return types of their read methods.
"""

__all__: list[str] = []
