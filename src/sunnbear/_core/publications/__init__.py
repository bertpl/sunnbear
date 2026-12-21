"""This package holds the publications that sunnbear cites, for its formula categories and its solvers alike.

- `Publication` holds 1 publication as a CSL-JSON item;
- `PublicationRegistry` finds a shipped publication by its citation key.

The folder ``csl_items`` holds 1 CSL-JSON file per shipped publication, named after its citation key, such as
``Ridders79.csl.json``. A formula category and a solver name a publication by that key, so a publication that both cite
is shipped once.
"""

from .publication import Publication
from .registry import PublicationRegistry

__all__ = ["Publication", "PublicationRegistry"]
